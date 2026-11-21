from django.db import transaction
from django.db.models import Q
from django.conf import settings
from django.core.mail import send_mail
from django.urls import reverse
import logging
from django.db.models import Max
from django.utils import timezone
from .models import Announcement, AnnouncementVersion, AuditLog, Notification, User

logger = logging.getLogger(__name__)


def log(request, action, announcement=None, details=''):
    forwarded = request.META.get('REMOTE_ADDR')
    AuditLog.objects.create(user=request.user if request.user.is_authenticated else None,
                            announcement=announcement, action=action, details=details,
                            ip_address=forwarded or None)


def snapshot(announcement, editor, note):
    last = announcement.versions.aggregate(n=Max('version_number'))['n'] or 0
    AnnouncementVersion.objects.create(
        announcement=announcement, edited_by=editor, version_number=last + 1,
        title=announcement.title, content=announcement.content,
        category=announcement.category, audience=announcement.audience,
        priority=announcement.priority, is_public=announcement.is_public,
        status=announcement.status, change_note=note[:255],
    )


def notify(user, announcement, message):
    """Persist in-app notice; queue email after a successful DB commit."""
    Notification.objects.create(user=user, announcement=announcement, message=message[:255])
    if not user.is_active or not user.email or not settings.EMAIL_NOTIFICATIONS_ENABLED:
        return
    email = user.email
    subject = f'MSU SND Announcement: {announcement.title}' if announcement else 'MSU SND Notification'
    site_url = settings.SITE_URL.rstrip('/')
    url = f'{site_url}{reverse("announcement_detail", args=[announcement.pk])}' if announcement else site_url
    body = f'{message}\n\nAnnouncement: {announcement.title if announcement else "MSU SND"}\nView: {url}\n\nMSU SND Announcement System'
    def send_after_commit():
        try:
            send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [email], fail_silently=False)
        except Exception:
            logger.exception('Email delivery failed for announcement %s', announcement.pk if announcement else 'none')
    transaction.on_commit(send_after_commit)


def notify_admins(announcement, message):
    # Older createsuperuser accounts may still have role='staff' in the DB.
    for user in User.objects.filter(is_active=True).filter(
        Q(role=User.Role.ADMIN) | Q(is_superuser=True)
    ).distinct():
        notify(user, announcement, message)


def can_see(user, announcement):
    if user.is_authenticated and user.is_active:
        if user.is_superuser or user.role == User.Role.ADMIN:
            return True
        if announcement.created_by_id == user.pk:
            return True
        if announcement.is_current:
            if user.role == User.Role.STAFF:
                return (announcement.audience in (Announcement.Audience.STAFF, Announcement.Audience.STAFF_FACULTY, Announcement.Audience.EVERYONE) or (announcement.is_public and announcement.audience == Announcement.Audience.STUDENTS))
            if user.role == User.Role.FACULTY:
                return (announcement.audience in (Announcement.Audience.FACULTY, Announcement.Audience.STAFF_FACULTY, Announcement.Audience.EVERYONE) or (announcement.is_public and announcement.audience == Announcement.Audience.STUDENTS))
        return False
    return announcement.is_current and announcement.is_public and announcement.audience in (Announcement.Audience.STUDENTS, Announcement.Audience.EVERYONE)


def can_edit(user, announcement):
    if not user.is_authenticated or not user.is_active:
        return False
    if user.is_superuser or user.role == User.Role.ADMIN:
        return True
    return announcement.created_by_id == user.pk and announcement.status in (
        Announcement.Status.DRAFT, Announcement.Status.REVISION, Announcement.Status.REJECTED)


def can_publish(user, announcement):
    if not user.is_authenticated or not user.is_active:
        return False
    if not (user.is_superuser or user.role == User.Role.ADMIN):
        return False
    # A staff/faculty submission must be approved first. Administrators may
    # publish their own drafts, or approved submissions from any author.
    return announcement.status == Announcement.Status.APPROVED or (
        announcement.status == Announcement.Status.DRAFT and
        announcement.created_by_id == user.pk
    )


def publish(announcement, actor, request):
    if not can_publish(actor, announcement):
        raise PermissionError('You cannot publish this announcement.')
    if announcement.expires_at and announcement.expires_at <= timezone.now():
        raise ValueError('Cannot publish an expired announcement.')
    with transaction.atomic():
        announcement.status = Announcement.Status.PUBLISHED
        announcement.published_at = timezone.now()
        announcement.save()
        snapshot(announcement, actor, 'Published')
        log(request, 'published', announcement)
        if announcement.created_by_id != actor.pk:
            notify(announcement.created_by, announcement, 'Your announcement has been published.')
        notify_published_audience(announcement, exclude_user_ids={actor.pk, announcement.created_by_id})


def notify_published_audience(announcement, exclude_user_ids=None):
    """Email registered personnel only when they can see the published item.

    Students/visitors have no accounts in V4, so they do not receive email.
    """
    excluded = exclude_user_ids or set()
    for user in User.objects.filter(is_active=True).exclude(pk__in=excluded).exclude(email=''):
        if can_see(user, announcement):
            notify(user, announcement, f'New published announcement: {announcement.title}')
