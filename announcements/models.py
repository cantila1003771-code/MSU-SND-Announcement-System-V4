from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models
from django.utils import timezone


class PortalUserManager(UserManager):
    """Keep new Django superusers aligned with the V4 Administrator role."""

    def create_superuser(self, username, email=None, password=None, **extra_fields):
        extra_fields['role'] = 'admin'
        return super().create_superuser(username, email=email, password=password, **extra_fields)


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = 'admin', 'System Administrator'
        STAFF = 'staff', 'Staff'
        FACULTY = 'faculty', 'Faculty'

    role = models.CharField(max_length=12, choices=Role.choices, default=Role.STAFF)
    email = models.EmailField(unique=True)
    objects = PortalUserManager()

    @property
    def portal_role(self):
        """Authoritative role for the project (independent of Django's is_staff flag).

        Older createsuperuser accounts can have role='staff' because that was
        the field's default. A superuser is always an Administrator here.
        """
        if self.is_superuser or self.role == self.Role.ADMIN:
            return self.Role.ADMIN
        return self.role

    @property
    def portal_role_label(self):
        return {
            self.Role.ADMIN: 'Administrator',
            self.Role.STAFF: 'Staff',
            self.Role.FACULTY: 'Faculty',
        }.get(self.portal_role, 'Unknown')

    def __str__(self):
        return self.get_full_name() or self.username


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'Categories'

    def __str__(self):
        return self.name


class Announcement(models.Model):
    class Audience(models.TextChoices):
        STUDENTS = 'students', 'Students'
        STAFF = 'staff', 'Staff'
        FACULTY = 'faculty', 'Faculty'
        STAFF_FACULTY = 'staff_faculty', 'Staff & Faculty'
        EVERYONE = 'everyone', 'Everyone'

    class Status(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        PENDING = 'pending', 'Pending Approval'
        REVISION = 'revision', 'Revision Requested'
        REJECTED = 'rejected', 'Rejected'
        APPROVED = 'approved', 'Approved'
        PUBLISHED = 'published', 'Published'
        ARCHIVED = 'archived', 'Archived'

    class Priority(models.TextChoices):
        NORMAL = 'normal', 'Normal'
        IMPORTANT = 'important', 'Important'
        URGENT = 'urgent', 'Urgent'

    title = models.CharField(max_length=255)
    content = models.TextField()
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='announcements')
    audience = models.CharField(max_length=16, choices=Audience.choices, default=Audience.STUDENTS)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.DRAFT)
    priority = models.CharField(max_length=12, choices=Priority.choices, default=Priority.NORMAL)
    is_public = models.BooleanField(default=False)
    created_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name='created_announcements')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_announcements')
    review_note = models.TextField(blank=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    archived_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [models.Index(fields=['status', 'audience', 'published_at'], name='announce_status_aud_idx')]

    @property
    def is_current(self):
        return self.status == self.Status.PUBLISHED and (not self.expires_at or self.expires_at > timezone.now())

    def __str__(self):
        return self.title


class AnnouncementVersion(models.Model):
    announcement = models.ForeignKey(Announcement, on_delete=models.CASCADE, related_name='versions')
    edited_by = models.ForeignKey(User, on_delete=models.PROTECT)
    version_number = models.PositiveIntegerField()
    title = models.CharField(max_length=255)
    content = models.TextField()
    category = models.ForeignKey(Category, on_delete=models.PROTECT)
    audience = models.CharField(max_length=16, choices=Announcement.Audience.choices)
    priority = models.CharField(max_length=12, choices=Announcement.Priority.choices)
    is_public = models.BooleanField(default=False)
    status = models.CharField(max_length=12, choices=Announcement.Status.choices)
    change_note = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-version_number']
        constraints = [models.UniqueConstraint(fields=['announcement', 'version_number'], name='unique_announcement_version')]


class AuditLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    announcement = models.ForeignKey(Announcement, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=64)
    details = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']


class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    announcement = models.ForeignKey(Announcement, on_delete=models.CASCADE, related_name='notifications', null=True, blank=True)
    message = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']


class Attachment(models.Model):
    announcement = models.ForeignKey(Announcement, on_delete=models.CASCADE, related_name='attachments')
    file = models.FileField(upload_to='announcement_files/%Y/%m/')
    original_name = models.CharField(max_length=255)
    uploaded_by = models.ForeignKey(User, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)
