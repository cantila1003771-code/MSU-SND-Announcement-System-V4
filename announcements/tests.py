from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from .models import User, Category, Announcement, AnnouncementVersion


class AnnouncementFlowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.cat = Category.objects.create(name='Academic')
        cls.admin = User.objects.create_user(username='admin', email='admin@example.test', password='GoodPass12345!', role='admin')
        cls.staff = User.objects.create_user(username='staff', email='staff@example.test', password='GoodPass12345!', role='staff')
        cls.faculty = User.objects.create_user(username='faculty', email='faculty@example.test', password='GoodPass12345!', role='faculty')

    def make(self, author=None, audience='students', status='published', is_public=True):
        return Announcement.objects.create(title='Campus Update', content='Test announcement details', category=self.cat,
            created_by=author or self.admin, audience=audience, status=status, is_public=is_public,
            published_at=timezone.now() if status == 'published' else None)

    def test_public_student_announcement_visible(self):
        item = self.make()
        self.assertContains(self.client.get(reverse('announcement_detail', args=[item.pk])), 'Campus Update')
        self.assertContains(self.client.get(reverse('public_list')), 'Campus Update')

    def test_staff_only_never_public(self):
        item = self.make(audience='staff', is_public=False)
        self.assertEqual(self.client.get(reverse('announcement_detail', args=[item.pk])).status_code, 404)
        self.assertNotContains(self.client.get(reverse('public_list')), 'Campus Update')

    def test_expired_announcement_hidden(self):
        item = self.make()
        item.expires_at = timezone.now() - timezone.timedelta(days=1)
        item.save()
        self.assertEqual(self.client.get(reverse('announcement_detail', args=[item.pk])).status_code, 404)

    def test_staff_submission_requires_review(self):
        self.client.force_login(self.staff)
        response = self.client.post(reverse('announcement_create'), {
            'title':'Faculty meeting', 'content':'Please attend', 'category':self.cat.pk,
            'audience':'staff', 'priority':'normal'})
        self.assertEqual(response.status_code, 302)
        item = Announcement.objects.get(title='Faculty meeting')
        self.assertEqual(item.status, 'draft')
        self.client.post(reverse('announcement_submit', args=[item.pk]))
        item.refresh_from_db()
        self.assertEqual(item.status, 'pending')
        self.assertEqual(self.client.post(reverse('announcement_publish', args=[item.pk])).status_code, 403)
        self.client.force_login(self.admin)
        self.client.post(reverse('approval_review', args=[item.pk]), {'decision':'approve','note':'Reviewed'})
        item.refresh_from_db()
        self.assertEqual(item.status, 'approved')
        self.client.post(reverse('announcement_publish', args=[item.pk]))
        item.refresh_from_db()
        self.assertEqual(item.status, 'published')
        self.assertGreaterEqual(item.versions.count(), 4)

    def test_staff_cannot_publish_directly(self):
        item = self.make(author=self.staff, status='draft')
        self.client.force_login(self.staff)
        self.assertEqual(self.client.post(reverse('announcement_publish', args=[item.pk])).status_code, 403)

    def test_non_admin_cannot_manage_users(self):
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(reverse('user_list')).status_code, 403)
        self.assertEqual(self.client.get(reverse('approval_list')).status_code, 403)

    def test_faculty_can_read_faculty_not_staff(self):
        faculty_item = self.make(audience='faculty', is_public=False)
        staff_item = self.make(audience='staff', is_public=False)
        self.client.force_login(self.faculty)
        self.assertEqual(self.client.get(reverse('announcement_detail', args=[faculty_item.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse('announcement_detail', args=[staff_item.pk])).status_code, 404)

    def test_get_does_not_logout(self):
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(reverse('logout')).status_code, 405)

    def test_version_history_private(self):
        item = self.make(author=self.staff, status='draft')
        self.client.force_login(self.faculty)
        self.assertEqual(self.client.get(reverse('version_list', args=[item.pk])).status_code, 403)


from django.test import override_settings
from django.core import mail
from .services import notify

class GmailNotificationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(username='recipient', email='recipient@example.test', password='GoodPass12345!', role='staff')
        cls.admin = User.objects.create_user(username='publisher', email='publisher@example.test', password='GoodPass12345!', role='admin')
        cls.category = Category.objects.create(name='Memo')
        cls.item = Announcement.objects.create(title='Important Notice', content='Details', category=cls.category, created_by=cls.admin, audience='staff', status='published', published_at=timezone.now())

    @override_settings(EMAIL_NOTIFICATIONS_ENABLED=True, EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
    def test_notification_email_after_commit(self):
        with self.captureOnCommitCallbacks(execute=True):
            notify(self.user, self.item, 'A new announcement is available')
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['recipient@example.test'])
        self.assertIn('Important Notice', mail.outbox[0].subject)


class RolePortalFlowTests(TestCase):
    """Guard against the formerly mixed Admin/Staff/Faculty portal flow."""

    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create(name='General')
        cls.superuser = User.objects.create_superuser(
            username='rootadmin', email='rootadmin@example.test', password='StrongPassword123!'
        )
        cls.staff = User.objects.create_user(
            username='staffportal', email='staffportal@example.test', password='StrongPassword123!', role='staff'
        )
        cls.faculty = User.objects.create_user(
            username='facultyportal', email='facultyportal@example.test', password='StrongPassword123!', role='faculty'
        )
        cls.staff_post = Announcement.objects.create(
            title='Staff only update', content='Staff details', category=cls.category,
            created_by=cls.superuser, audience='staff', status='published', published_at=timezone.now()
        )
        cls.faculty_post = Announcement.objects.create(
            title='Faculty only update', content='Faculty details', category=cls.category,
            created_by=cls.superuser, audience='faculty', status='published', published_at=timezone.now()
        )
        cls.staff_draft = Announcement.objects.create(
            title='Staff private draft', content='Draft details', category=cls.category,
            created_by=cls.staff, audience='staff', status='draft'
        )

    def test_existing_superuser_with_staff_role_has_admin_portal(self):
        self.assertEqual(self.superuser.role, 'staff')  # old default in existing schema
        self.assertEqual(self.superuser.portal_role, 'admin')
        self.client.force_login(self.superuser)
        response = self.client.get(reverse('dashboard'), follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.resolver_match.url_name, 'admin_dashboard')
        self.assertContains(response, 'Administrator Dashboard')
        self.assertContains(response, 'Administrator Portal')
        self.assertNotContains(response, 'Staff Portal')

    def test_staff_lands_only_in_staff_dashboard(self):
        self.client.force_login(self.staff)
        response = self.client.get(reverse('dashboard'), follow=True)
        self.assertEqual(response.resolver_match.url_name, 'staff_dashboard')
        self.assertContains(response, 'Staff Dashboard')
        self.assertContains(response, 'Staff Portal')
        self.assertNotContains(response, 'Administrator Dashboard')
        self.assertNotContains(response, 'Manage Users')

    def test_faculty_lands_only_in_faculty_dashboard(self):
        self.client.force_login(self.faculty)
        response = self.client.get(reverse('dashboard'), follow=True)
        self.assertEqual(response.resolver_match.url_name, 'faculty_dashboard')
        self.assertContains(response, 'Faculty Dashboard')
        self.assertContains(response, 'Faculty Portal')
        self.assertNotContains(response, 'Manage Users')

    def test_cannot_visit_another_roles_dashboard(self):
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(reverse('admin_dashboard')).status_code, 403)
        self.assertEqual(self.client.get(reverse('faculty_dashboard')).status_code, 403)
        self.client.force_login(self.faculty)
        self.assertEqual(self.client.get(reverse('staff_dashboard')).status_code, 403)
        self.client.force_login(self.superuser)
        self.assertEqual(self.client.get(reverse('staff_dashboard')).status_code, 403)

    def test_personnel_announcements_filtered_by_audience(self):
        self.client.force_login(self.staff)
        response = self.client.get(reverse('personnel_feed'))
        self.assertContains(response, 'Staff only update')
        self.assertNotContains(response, 'Faculty only update')
        self.client.force_login(self.faculty)
        response = self.client.get(reverse('personnel_feed'))
        self.assertContains(response, 'Faculty only update')
        self.assertNotContains(response, 'Staff only update')

    def test_staff_only_sees_own_drafts_in_manage_list(self):
        self.client.force_login(self.faculty)
        self.assertNotContains(self.client.get(reverse('manage_list')), 'Staff private draft')
        self.client.force_login(self.staff)
        self.assertContains(self.client.get(reverse('manage_list')), 'Staff private draft')
        self.client.force_login(self.superuser)
        self.assertContains(self.client.get(reverse('manage_list')), 'Staff private draft')

    def test_admin_notification_includes_legacy_superuser(self):
        from .services import notify_admins
        with self.captureOnCommitCallbacks(execute=True):
            notify_admins(self.staff_draft, 'Announcement pending')
        self.assertTrue(self.superuser.notifications.filter(message='Announcement pending').exists())

    def test_public_listing_keeps_public_navigation_when_logged_in(self):
        self.client.force_login(self.staff)
        response = self.client.get(reverse('public_list'))
        self.assertContains(response, 'My Dashboard')
        self.assertNotContains(response, 'My Submissions')

    def test_login_redirects_by_role(self):
        for username, landing in (
            ('rootadmin', 'admin_dashboard'),
            ('staffportal', 'staff_dashboard'),
            ('facultyportal', 'faculty_dashboard'),
        ):
            self.client.logout()
            response = self.client.post(reverse('login'), {
                'username': username,
                'password': 'StrongPassword123!',
            }, follow=True)
            self.assertEqual(response.resolver_match.url_name, landing)
            self.assertEqual(response.status_code, 200)
