# Initial schema for the MSU SND Announcement System V3.
import django.contrib.auth.models
import django.contrib.auth.validators
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models
import django.utils.timezone


class Migration(migrations.Migration):
    initial = True
    dependencies = [('auth', '0012_alter_user_first_name_max_length')]
    operations = [
        migrations.CreateModel(
            name='User',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('password', models.CharField(max_length=128, verbose_name='password')),
                ('last_login', models.DateTimeField(blank=True, null=True, verbose_name='last login')),
                ('is_superuser', models.BooleanField(default=False, help_text='Designates that this user has all permissions without explicitly assigning them.', verbose_name='superuser status')),
                ('username', models.CharField(error_messages={'unique': 'A user with that username already exists.'}, help_text='Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.', max_length=150, unique=True, validators=[django.contrib.auth.validators.UnicodeUsernameValidator()], verbose_name='username')),
                ('first_name', models.CharField(blank=True, max_length=150, verbose_name='first name')),
                ('last_name', models.CharField(blank=True, max_length=150, verbose_name='last name')),
                ('email', models.EmailField(max_length=254, unique=True)),
                ('is_staff', models.BooleanField(default=False, help_text='Designates whether the user can log into this admin site.', verbose_name='staff status')),
                ('is_active', models.BooleanField(default=True, help_text='Designates whether this user should be treated as active. Unselect this instead of deleting accounts.', verbose_name='active')),
                ('date_joined', models.DateTimeField(default=django.utils.timezone.now, verbose_name='date joined')),
                ('role', models.CharField(choices=[('admin','System Administrator'),('staff','Staff'),('faculty','Faculty')], default='staff', max_length=12)),
                ('groups', models.ManyToManyField(blank=True, help_text='The groups this user belongs to. A user will get all permissions granted to each of their groups.', related_name='user_set', related_query_name='user', to='auth.group', verbose_name='groups')),
                ('user_permissions', models.ManyToManyField(blank=True, help_text='Specific permissions for this user.', related_name='user_set', related_query_name='user', to='auth.permission', verbose_name='user permissions')),
            ],
            managers=[('objects', django.contrib.auth.models.UserManager())],
        ),
        migrations.CreateModel(name='Category', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('name', models.CharField(max_length=100, unique=True)),
            ('description', models.TextField(blank=True)),
        ], options={'ordering': ['name'], 'verbose_name_plural': 'Categories'}),
        migrations.CreateModel(name='Announcement', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('title', models.CharField(max_length=255)),
            ('content', models.TextField()),
            ('audience', models.CharField(choices=[('students','Students'),('staff','Staff'),('faculty','Faculty'),('staff_faculty','Staff & Faculty'),('everyone','Everyone')], default='students', max_length=16)),
            ('status', models.CharField(choices=[('draft','Draft'),('pending','Pending Approval'),('revision','Revision Requested'),('rejected','Rejected'),('approved','Approved'),('published','Published'),('archived','Archived')], default='draft', max_length=12)),
            ('priority', models.CharField(choices=[('normal','Normal'),('important','Important'),('urgent','Urgent')], default='normal', max_length=12)),
            ('is_public', models.BooleanField(default=False)),
            ('review_note', models.TextField(blank=True)),
            ('submitted_at', models.DateTimeField(blank=True, null=True)),
            ('approved_at', models.DateTimeField(blank=True, null=True)),
            ('published_at', models.DateTimeField(blank=True, null=True)),
            ('expires_at', models.DateTimeField(blank=True, null=True)),
            ('archived_at', models.DateTimeField(blank=True, null=True)),
            ('created_at', models.DateTimeField(auto_now_add=True)),
            ('updated_at', models.DateTimeField(auto_now=True)),
            ('approved_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='approved_announcements', to=settings.AUTH_USER_MODEL)),
            ('category', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='announcements', to='announcements.category')),
            ('created_by', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='created_announcements', to=settings.AUTH_USER_MODEL)),
        ], options={'ordering': ['-created_at']}),
        migrations.CreateModel(name='AnnouncementVersion', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('version_number', models.PositiveIntegerField()),
            ('title', models.CharField(max_length=255)),
            ('content', models.TextField()),
            ('audience', models.CharField(choices=[('students','Students'),('staff','Staff'),('faculty','Faculty'),('staff_faculty','Staff & Faculty'),('everyone','Everyone')], max_length=16)),
            ('priority', models.CharField(choices=[('normal','Normal'),('important','Important'),('urgent','Urgent')], max_length=12)),
            ('is_public', models.BooleanField(default=False)),
            ('status', models.CharField(choices=[('draft','Draft'),('pending','Pending Approval'),('revision','Revision Requested'),('rejected','Rejected'),('approved','Approved'),('published','Published'),('archived','Archived')], max_length=12)),
            ('change_note', models.CharField(blank=True, max_length=255)),
            ('created_at', models.DateTimeField(auto_now_add=True)),
            ('announcement', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='versions', to='announcements.announcement')),
            ('category', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='announcements.category')),
            ('edited_by', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to=settings.AUTH_USER_MODEL)),
        ], options={'ordering': ['-version_number']}),
        migrations.CreateModel(name='AuditLog', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('action', models.CharField(max_length=64)),
            ('details', models.TextField(blank=True)),
            ('ip_address', models.GenericIPAddressField(blank=True, null=True)),
            ('created_at', models.DateTimeField(auto_now_add=True)),
            ('announcement', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='announcements.announcement')),
            ('user', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL)),
        ], options={'ordering': ['-created_at']}),
        migrations.CreateModel(name='Notification', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('message', models.CharField(max_length=255)),
            ('is_read', models.BooleanField(default=False)),
            ('created_at', models.DateTimeField(auto_now_add=True)),
            ('announcement', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='notifications', to='announcements.announcement')),
            ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='notifications', to=settings.AUTH_USER_MODEL)),
        ], options={'ordering': ['-created_at']}),
        migrations.CreateModel(name='Attachment', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('file', models.FileField(upload_to='announcement_files/%Y/%m/')),
            ('original_name', models.CharField(max_length=255)),
            ('created_at', models.DateTimeField(auto_now_add=True)),
            ('announcement', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='attachments', to='announcements.announcement')),
            ('uploaded_by', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to=settings.AUTH_USER_MODEL)),
        ]),
        migrations.AddIndex(model_name='announcement', index=models.Index(fields=['status','audience','published_at'], name='announce_status_aud_idx')),
        migrations.AddConstraint(model_name='announcementversion', constraint=models.UniqueConstraint(fields=('announcement','version_number'), name='unique_announcement_version')),
    ]
