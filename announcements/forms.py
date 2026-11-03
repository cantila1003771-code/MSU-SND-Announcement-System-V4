from pathlib import Path
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import User, Announcement, Category


class PersonnelForm(UserCreationForm):
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    email = forms.EmailField()

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'role', 'is_active', 'password1', 'password2')


class PersonnelEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'role', 'is_active')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk and self.instance.is_superuser:
            # An old createsuperuser row may have been stored with role='staff'.
            self.fields['role'].initial = User.Role.ADMIN

    def clean_role(self):
        role = self.cleaned_data['role']
        if self.instance.pk and self.instance.is_superuser and role != User.Role.ADMIN:
            raise ValidationError('A Django superuser must use the Administrator role.')
        return role


class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ('title', 'content', 'category', 'audience', 'priority', 'is_public', 'expires_at')
        widgets = {
            'content': forms.Textarea(attrs={'rows': 10}),
            'expires_at': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        self.fields['expires_at'].input_formats = ['%Y-%m-%dT%H:%M', '%Y-%m-%d %H:%M:%S']

    def clean(self):
        data = super().clean()
        expires = data.get('expires_at')
        if expires and expires <= timezone.now():
            self.add_error('expires_at', 'Expiration must be in the future.')
        if data.get('is_public') and data.get('audience') not in (Announcement.Audience.STUDENTS, Announcement.Audience.EVERYONE):
            self.add_error('is_public', 'Only Students or Everyone announcements may be public.')
        return data


class ReviewForm(forms.Form):
    decision = forms.ChoiceField(choices=[('approve', 'Approve'), ('reject', 'Reject'), ('revision', 'Request revision')])
    note = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), required=False, max_length=2000)

    def clean(self):
        data = super().clean()
        if data.get('decision') in ('reject', 'revision') and not data.get('note', '').strip():
            self.add_error('note', 'Feedback is required for rejection or revision.')
        return data


class AttachmentForm(forms.Form):
    file = forms.FileField()

    def clean_file(self):
        f = self.cleaned_data['file']
        if f.size > 5 * 1024 * 1024:
            raise ValidationError('Maximum file size is 5 MB.')
        allowed = {'.pdf', '.png', '.jpg', '.jpeg'}
        ext = Path(f.name).suffix.lower()
        if ext not in allowed:
            raise ValidationError('Allowed file types: PDF, PNG, JPG.')
        header = f.read(16)
        f.seek(0)
        if ext == '.pdf' and not header.startswith(b'%PDF-'):
            raise ValidationError('Invalid PDF file.')
        if ext == '.png' and not header.startswith(b'\x89PNG\r\n\x1a\n'):
            raise ValidationError('Invalid PNG file.')
        if ext in ('.jpg', '.jpeg') and not header.startswith(b'\xff\xd8\xff'):
            raise ValidationError('Invalid JPEG file.')
        return f
