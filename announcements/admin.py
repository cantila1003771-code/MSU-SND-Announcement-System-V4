from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Category, Announcement, AnnouncementVersion, AuditLog, Notification, Attachment

@admin.register(User)
class PersonnelAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (('University role', {'fields': ('role',)}),)
    add_fieldsets = UserAdmin.add_fieldsets + (('University role', {'fields': ('role', 'email')}),)
    list_display = ('username', 'email', 'role', 'is_active', 'is_staff')

admin.site.register(Category)
admin.site.register(Announcement)
admin.site.register(AnnouncementVersion)
admin.site.register(AuditLog)
admin.site.register(Notification)
admin.site.register(Attachment)
