from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models.deletion import ProtectedError
from django.forms import modelform_factory
from django.db.models import Q
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator
from .forms import PersonnelForm, PersonnelEditForm, AnnouncementForm, ReviewForm, AttachmentForm
from .models import User, Announcement, Category, AuditLog, Notification, Attachment
from .services import log, snapshot, notify, notify_admins, can_see, can_edit, can_publish, publish


class PersonnelLoginView(LoginView):
    template_name = 'registration/login.html'
    redirect_authenticated_user = True


def is_admin(user):
    return user.is_authenticated and user.is_active and user.portal_role == User.Role.ADMIN


def require_admin(request):
    if not is_admin(request.user):
        raise PermissionDenied


def current_published():
    return Announcement.objects.filter(status=Announcement.Status.PUBLISHED).filter(
        Q(expires_at__isnull=True) | Q(expires_at__gt=timezone.now()))


def public_queryset():
    return current_published().filter(is_public=True, audience__in=[Announcement.Audience.STUDENTS, Announcement.Audience.EVERYONE])


def apply_search(qs, request):
    keyword = request.GET.get('q', '').strip()[:100]
    category = request.GET.get('category', '')
    if keyword:
        qs = qs.filter(Q(title__icontains=keyword) | Q(content__icontains=keyword))
    if category.isdigit():
        qs = qs.filter(category_id=int(category))
    return qs


def home(request):
    recent = public_queryset().select_related('category', 'created_by').order_by('-published_at')[:6]
    return render(request, 'announcements/home.html', {'recent': recent})


def public_list(request):
    qs = apply_search(public_queryset().select_related('category'), request)
    audience_filter = request.GET.get('audience', '')
    if audience_filter in ('students', 'everyone'):
        qs = qs.filter(audience=audience_filter)
    qs = qs.order_by('-published_at')
    return render(request, 'announcements/public_list.html', {
        'page': Paginator(qs, 9).get_page(request.GET.get('page')),
        'categories': Category.objects.all(), 'q': request.GET.get('q', ''),
        'category_filter': request.GET.get('category', ''),
        'audience_filter': audience_filter,
    })


def announcement_detail(request, pk):
    item = get_object_or_404(Announcement.objects.select_related('category', 'created_by'), pk=pk)
    if not can_see(request.user, item):
        raise Http404('Announcement not found')
    user = request.user
    author = user.is_authenticated and item.created_by_id == user.pk
    admin = is_admin(user)
    editable = can_edit(user, item)
    publishable = can_publish(user, item)
    return render(request, 'announcements/detail.html', {
        'item': item,
        'editable': editable,
        'can_publish': publishable,
        'is_author': author,
        'can_submit': author and not admin and item.status in (
            Announcement.Status.DRAFT, Announcement.Status.REVISION, Announcement.Status.REJECTED),
        'show_actions': editable or publishable or author,
        'can_view_feedback': admin or author,
    })


def visible_personnel_announcements(user):
    """Published, non-expired announcements visible to one personnel user."""
    if user.portal_role == User.Role.STAFF:
        audience_filter = Q(audience__in=[
            Announcement.Audience.STAFF, Announcement.Audience.STAFF_FACULTY,
            Announcement.Audience.EVERYONE,
        ])
    elif user.portal_role == User.Role.FACULTY:
        audience_filter = Q(audience__in=[
            Announcement.Audience.FACULTY, Announcement.Audience.STAFF_FACULTY,
            Announcement.Audience.EVERYONE,
        ])
    else:
        raise PermissionDenied
    return current_published().filter(
        audience_filter | Q(audience=Announcement.Audience.STUDENTS, is_public=True)
        | Q(created_by=user)
    ).distinct()


@login_required
def dashboard(request):
    """Post-login gateway. Never show a generic admin-style page to staff/faculty."""
    role = request.user.portal_role
    if role == User.Role.ADMIN:
        return redirect('admin_dashboard')
    if role == User.Role.STAFF:
        return redirect('staff_dashboard')
    if role == User.Role.FACULTY:
        return redirect('faculty_dashboard')
    raise PermissionDenied


@login_required
def admin_dashboard(request):
    require_admin(request)
    qs = Announcement.objects.all()
    pending = qs.filter(status=Announcement.Status.PENDING)
    return render(request, 'announcements/dashboard.html', {
        'total': qs.count(),
        'published': qs.filter(status=Announcement.Status.PUBLISHED).count(),
        'pending': pending.count(),
        'rejected': qs.filter(status=Announcement.Status.REJECTED).count(),
        'recent': qs.select_related('category', 'created_by').order_by('-updated_at')[:8],
    })


def _personnel_dashboard(request):
    user = request.user
    mine = Announcement.objects.filter(created_by=user)
    feed = visible_personnel_announcements(user)
    return render(request, 'announcements/personnel_dashboard.html', {
        'my_total': mine.count(),
        'my_pending': mine.filter(status=Announcement.Status.PENDING).count(),
        'my_revision': mine.filter(status__in=[
            Announcement.Status.REVISION, Announcement.Status.REJECTED
        ]).count(),
        'my_published': mine.filter(status=Announcement.Status.PUBLISHED).count(),
        'recent': mine.select_related('category', 'created_by').order_by('-updated_at')[:6],
        'audience_updates': feed.select_related('category', 'created_by').order_by('-published_at')[:5],
    })


@login_required
def staff_dashboard(request):
    if request.user.portal_role != User.Role.STAFF:
        raise PermissionDenied
    return _personnel_dashboard(request)


@login_required
def faculty_dashboard(request):
    if request.user.portal_role != User.Role.FACULTY:
        raise PermissionDenied
    return _personnel_dashboard(request)


@login_required
def personnel_feed(request):
    """Read-only inbox of announcements sent to this personnel role."""
    if request.user.portal_role not in (User.Role.STAFF, User.Role.FACULTY):
        raise PermissionDenied
    qs = apply_search(visible_personnel_announcements(request.user), request)
    return render(request, 'announcements/personnel_feed.html', {
        'page': Paginator(qs.select_related('category', 'created_by').order_by('-published_at'), 12)
                .get_page(request.GET.get('page')),
        'q': request.GET.get('q', ''),
        'categories': Category.objects.all(),
        'category_filter': request.GET.get('category', ''),
    })

@login_required
def manage_list(request):
    if is_admin(request.user):
        qs = Announcement.objects.all()
    else:
        qs = Announcement.objects.filter(created_by=request.user)
    qs = apply_search(qs, request)
    status = request.GET.get('status', '')
    if status in Announcement.Status.values:
        qs = qs.filter(status=status)
    return render(request, 'announcements/manage_list.html', {
        'page': Paginator(qs.select_related('category', 'created_by').order_by('-updated_at'), 12).get_page(request.GET.get('page')),
        'categories': Category.objects.all(), 'q': request.GET.get('q', ''),
        'status_filter': status, 'category_filter': request.GET.get('category', ''),
        'statuses': Announcement.Status.choices,
    })


@login_required
def announcement_create(request):
    form = AnnouncementForm(request.POST or None, user=request.user)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            item = form.save(commit=False)
            item.created_by = request.user
            item.status = Announcement.Status.DRAFT
            item.save()
            snapshot(item, request.user, 'Initial draft')
            log(request, 'created', item)
        messages.success(request, 'Draft created successfully.')
        return redirect('announcement_detail', pk=item.pk)
    return render(request, 'announcements/announcement_form.html', {'form': form, 'editing': False})


@login_required
def announcement_edit(request, pk):
    item = get_object_or_404(Announcement, pk=pk)
    if not can_edit(request.user, item):
        raise PermissionDenied
    form = AnnouncementForm(request.POST or None, instance=item, user=request.user)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            obj = form.save(commit=False)
            # Edits to a published announcement by the admin must be re-published explicitly.
            if item.status == Announcement.Status.PUBLISHED:
                obj.status = Announcement.Status.DRAFT
                obj.published_at = None
            obj.save()
            snapshot(obj, request.user, 'Edited announcement')
            log(request, 'edited', obj)
        messages.success(request, 'Changes saved.')
        return redirect('announcement_detail', pk=item.pk)
    return render(request, 'announcements/announcement_form.html', {'form': form, 'editing': True, 'item': item})


@login_required
def announcement_delete(request, pk):
    """Hard-delete never-submitted drafts; retain reviewed/published records in the archive."""
    item = get_object_or_404(Announcement, pk=pk)
    allowed = (item.status == Announcement.Status.DRAFT and
               (is_admin(request.user) or item.created_by_id == request.user.pk))
    if not allowed:
        raise PermissionDenied
    if request.method == 'POST':
        # Store file references before cascading; delete files only after DB commit.
        files = [(attachment.file.storage, attachment.file.name)
                 for attachment in item.attachments.all() if attachment.file]
        with transaction.atomic():
            title = item.title
            item.delete()
            log(request, 'draft_deleted', details=f'Deleted draft: {title[:150]}')
            if files:
                def remove_files():
                    for storage, path in files:
                        storage.delete(path)
                transaction.on_commit(remove_files)
        messages.success(request, 'Draft deleted.')
        return redirect('manage_list')
    return render(request, 'announcements/confirm_delete.html', {
        'item_name': item.title, 'kind': 'draft announcement', 'cancel_url': 'announcement_detail',
        'cancel_pk': item.pk,
    })


@login_required
@require_POST
def announcement_submit(request, pk):
    item = get_object_or_404(Announcement, pk=pk)
    if is_admin(request.user) or item.created_by_id != request.user.pk or item.status not in ('draft', 'revision', 'rejected'):
        raise PermissionDenied
    with transaction.atomic():
        item.status = Announcement.Status.PENDING
        item.submitted_at = timezone.now()
        item.review_note = ''
        item.save()
        snapshot(item, request.user, 'Submitted for approval')
        log(request, 'submitted', item)
        notify_admins(item, f'New announcement awaiting review: {item.title}')
    messages.success(request, 'Submitted for administrator review.')
    return redirect('announcement_detail', pk=pk)


@login_required
@require_POST
def announcement_publish(request, pk):
    item = get_object_or_404(Announcement, pk=pk)
    if not can_publish(request.user, item):
        raise PermissionDenied
    if item.status == Announcement.Status.ARCHIVED:
        messages.error(request, 'Archived announcements cannot be directly published.')
        return redirect('announcement_detail', pk=pk)
    try:
        publish(item, request.user, request)
    except ValueError as exc:
        messages.error(request, str(exc))
    else:
        messages.success(request, 'Announcement published.')
    return redirect('announcement_detail', pk=pk)


@login_required
@require_POST
def announcement_archive(request, pk):
    require_admin(request)
    item = get_object_or_404(Announcement, pk=pk)
    with transaction.atomic():
        item.status = Announcement.Status.ARCHIVED
        item.archived_at = timezone.now()
        item.save()
        snapshot(item, request.user, 'Archived')
        log(request, 'archived', item)
    messages.success(request, 'Announcement archived.')
    return redirect('manage_list')


@login_required
def approval_list(request):
    require_admin(request)
    qs = Announcement.objects.filter(status=Announcement.Status.PENDING).select_related('created_by', 'category')
    return render(request, 'announcements/approval_list.html', {'page': Paginator(qs, 15).get_page(request.GET.get('page'))})


@login_required
def approval_review(request, pk):
    require_admin(request)
    item = get_object_or_404(Announcement, pk=pk, status=Announcement.Status.PENDING)
    form = ReviewForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        decision = form.cleaned_data['decision']
        note = form.cleaned_data['note'].strip()
        with transaction.atomic():
            item.review_note = note
            item.approved_by = request.user if decision == 'approve' else None
            item.approved_at = timezone.now() if decision == 'approve' else None
            item.status = {'approve': Announcement.Status.APPROVED,
                           'reject': Announcement.Status.REJECTED,
                           'revision': Announcement.Status.REVISION}[decision]
            item.save()
            snapshot(item, request.user, f'Review: {decision}')
            log(request, f'review_{decision}', item, note)
            notify(item.created_by, item, f'Announcement review: {dict(approve="approved", reject="rejected", revision="revision requested")[decision]}. {note}'.strip())
        messages.success(request, f'Review decision recorded: {decision}.')
        return redirect('announcement_detail', pk=pk)
    return render(request, 'announcements/approval_review.html', {'item': item, 'form': form})


@login_required
def version_list(request, pk):
    item = get_object_or_404(Announcement, pk=pk)
    if not (is_admin(request.user) or item.created_by_id == request.user.pk):
        raise PermissionDenied
    return render(request, 'announcements/versions.html', {'item': item,
        'versions': item.versions.select_related('edited_by', 'category')})


@login_required
def user_list(request):
    require_admin(request)
    return render(request, 'announcements/users.html', {'users': User.objects.order_by('username')})


@login_required
def user_create(request):
    require_admin(request)
    form = PersonnelForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        log(request, 'user_created', details=f'Account {user.username} created')
        messages.success(request, 'Personnel account created.')
        return redirect('user_list')
    return render(request, 'announcements/user_form.html', {'form': form, 'editing': False})


@login_required
def user_edit(request, pk):
    require_admin(request)
    user = get_object_or_404(User, pk=pk)
    form = PersonnelEditForm(request.POST or None, instance=user)
    if request.method == 'POST' and form.is_valid():
        obj = form.save(commit=False)
        if obj.pk == request.user.pk and (not obj.is_active or (obj.role != User.Role.ADMIN and not obj.is_superuser)):
            form.add_error(None, 'You cannot deactivate or demote your own administrator account.')
        else:
            obj.save()
            log(request, 'user_updated', details=f'Account {obj.username} updated')
            messages.success(request, 'Personnel account updated.')
            return redirect('user_list')
    return render(request, 'announcements/user_form.html', {'form': form, 'editing': True})


@login_required
def category_list(request):
    require_admin(request)
    return render(request, 'announcements/categories.html', {'categories': Category.objects.all()})


def category_form_class():
    return modelform_factory(Category, fields=('name', 'description'))


@login_required
def category_create(request):
    require_admin(request)
    form = category_form_class()(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        category = form.save()
        log(request, 'category_created', details=category.name)
        messages.success(request, 'Category created.')
        return redirect('category_list')
    return render(request, 'announcements/category_form.html', {'form': form, 'editing': False})


@login_required
def category_edit(request, pk):
    require_admin(request)
    category = get_object_or_404(Category, pk=pk)
    form = category_form_class()(request.POST or None, instance=category)
    if request.method == 'POST' and form.is_valid():
        category = form.save()
        log(request, 'category_updated', details=category.name)
        messages.success(request, 'Category updated.')
        return redirect('category_list')
    return render(request, 'announcements/category_form.html', {'form': form, 'editing': True})


@login_required
def category_delete(request, pk):
    require_admin(request)
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        try:
            with transaction.atomic():
                name = category.name
                category.delete()
                log(request, 'category_deleted', details=name)
        except ProtectedError:
            messages.error(request, 'This category is in use and cannot be deleted. Rename it instead.')
        else:
            messages.success(request, 'Category deleted.')
        return redirect('category_list')
    return render(request, 'announcements/confirm_delete.html', {
        'item_name': category.name, 'kind': 'category', 'cancel_url': 'category_list',
    })


@login_required
def audit_list(request):
    require_admin(request)
    qs = AuditLog.objects.select_related('user', 'announcement')
    return render(request, 'announcements/logs.html', {'page': Paginator(qs, 30).get_page(request.GET.get('page'))})


@login_required
def notification_list(request):
    return render(request, 'announcements/notifications.html', {
        'notifications': request.user.notifications.all()[:60]})


@login_required
@require_POST
def notification_read(request, pk):
    note = get_object_or_404(Notification, pk=pk, user=request.user)
    note.is_read = True
    note.save(update_fields=['is_read'])
    return redirect('notification_list')


@login_required
def attachment_upload(request, pk):
    item = get_object_or_404(Announcement, pk=pk)
    if not can_edit(request.user, item):
        raise PermissionDenied
    form = AttachmentForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        f = form.cleaned_data['file']
        Attachment.objects.create(announcement=item, file=f, original_name=f.name[:255], uploaded_by=request.user)
        log(request, 'attachment_uploaded', item, f.name[:255])
        messages.success(request, 'Attachment uploaded.')
        return redirect('announcement_detail', pk=pk)
    return render(request, 'announcements/attachment_form.html', {'form': form, 'item': item})


def attachment_download(request, pk):
    attachment = get_object_or_404(Attachment.objects.select_related('announcement'), pk=pk)
    if not can_see(request.user, attachment.announcement):
        raise Http404('Attachment not found')
    try:
        return FileResponse(attachment.file.open('rb'), as_attachment=True, filename=attachment.original_name)
    except FileNotFoundError:
        raise Http404('File not found')


@login_required
@require_POST
def logout_view(request):
    logout(request)
    return redirect('home')
