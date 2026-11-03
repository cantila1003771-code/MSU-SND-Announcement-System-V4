from .models import Notification, User


def portal_context(request):
    user = request.user
    page_name = getattr(getattr(request, 'resolver_match', None), 'url_name', None)
    public_shell = page_name in ('home', 'public_list', 'login')
    authenticated = user.is_authenticated and user.is_active
    return {
        'unread_count': Notification.objects.filter(user=user, is_read=False).count() if authenticated else 0,
        'portal_role': user.portal_role if authenticated else '',
        'portal_role_label': user.portal_role_label if authenticated else '',
        'is_portal_admin': authenticated and user.portal_role == User.Role.ADMIN,
        'is_personnel': authenticated and user.portal_role in (User.Role.STAFF, User.Role.FACULTY),
        'show_workspace': authenticated and not public_shell,
    }
