# MSU SND Announcement System V4 — Django

A university announcement portal for **Mindanao State University – Sultan Naga Dimaporo**. Accounts are **Administrator, Staff, and Faculty**; **Students/Visitors** read eligible public announcements without accounts. The project is a Django app, not Laravel.

## Available features

- Public announcements, search, category and audience filters, responsive pages
- Role-based login and different Administrator, Staff, Faculty dashboards
- Announcement drafts: create, view, edit, and permanently delete **only never-submitted drafts**
- Staff/Faculty submission → Administrator review (approve, reject, request revision) → Administrator publish; published content can be archived
- Category create/view/edit/delete; delete is blocked while a category is referenced
- Administrator account creation/editing (deactivation replaces deletion); audit logs, attachment upload/download, versions, internal notifications
- Optional Gmail SMTP notification delivery when correctly configured; SMTP sending has **not** been confirmed on the owner's account

## Apply this source update safely to an existing Windows installation

1. **Back up your complete existing project folder and MySQL database** before replacing source code.
2. Copy these source files over your existing folder `C:\xampp\htdocs\MSU-SND-Announcement-System-V4`, keeping your own **`.venv`, `.git`, `.env`, `media`, `db.sqlite3` and database backups**. The clean ZIP intentionally omits all of those. Do **not** delete the original files.
3. Open VS Code at that project folder. Ensure the Windows **MySQL2610** service is running on port **3308**.
4. If needed, install dependencies in your existing virtual environment: `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`.
5. Start PowerShell in the project root. If running local scripts is blocked, use a VS Code PowerShell terminal with a session-only policy such as `Set-ExecutionPolicy -Scope Process Bypass` after reviewing the script.
6. **First run after applying the update:** `.\start_v4.ps1 -Initialize`. This prompts privately for your `msu_snd` MySQL password, checks Django, runs the new **state-only migration**, seeds categories, and starts the server.
7. **Later runs:** `.\start_v4.ps1` (does not rerun migrations). Go to `http://127.0.0.1:8000/`.
8. Stop with **Ctrl+C**. Source edits are local until **you** choose to commit and push to GitHub.

### Alternative: manual PowerShell connection

If your school uses different MySQL host/port credentials, configure them in the terminal before running any Django commands. For the currently verified local connection:

```powershell
$env:DJANGO_DEBUG = '1'
$env:MYSQL_DATABASE = 'msu_snd_announcement_db'
$env:MYSQL_USER = 'msu_snd'
$env:MYSQL_HOST = '127.0.0.1'
$env:MYSQL_PORT = '3308'
$secret = Read-Host 'MySQL password' -AsSecureString
$env:MYSQL_PASSWORD = [System.Net.NetworkCredential]::new('', $secret).Password
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_categories
.\.venv\Scripts\python.exe manage.py test announcements
.\.venv\Scripts\python.exe manage.py runserver
```

**Important:** If `MYSQL_DATABASE` is **not** set, the app defaults to SQLite for temporary tests. Don't confuse SQLite content with actual MySQL records. You can inspect the DB engine using:

```powershell
.\.venv\Scripts\python.exe manage.py shell -c "from django.db import connection; print(connection.settings_dict['ENGINE'],connection.settings_dict['NAME'],connection.settings_dict['PORT'])"
```

Expected for the owner's workstation: `django.db.backends.mysql`, `msu_snd_announcement_db`, and `3308`.

### Roles and credentials

- Create a genuine superuser with `python manage.py createsuperuser` while connected to the desired database. **New** superusers get `role='admin'`. Existing legacy superusers still display as Administrators; run `python manage.py sync_admin_roles` if you want to align stored role values.
- Only Administrators may manage accounts and categories, decide review requests, publish and archive. Administrator-authored drafts can be published directly. Staff/Faculty submissions must be approved first.
- Keep passwords only in local environment variables. `.env.example` is illustrative. Do not paste passwords into chat or check them into Git.

### Tests and status

Run `python manage.py test` to check role restrictions, CRUD and workflow. The supplied test suite is designed for a temporary **SQLite test database** when MySQL variables are not set. MySQL compatibility and Gmail delivery must still be verified on your local Windows setup.

### Email notifications

Use `EMAIL_NOTIFICATIONS_ENABLED=1` and configure `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` (Gmail App Password), SMTP host and port in the environment. For a safe non-sending trial, set:

```powershell
$env:DJANGO_EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
$env:EMAIL_NOTIFICATIONS_ENABLED = '1'
```

The above logs emails locally; **it does not send them**. Actual email success requires a valid Gmail sender, credentials, Internet access, and a delivery test. Students/Visitors do not have accounts and do not receive emails.

### Production/cloud readiness

The project runs locally but has **not** been certified for cloud hosting. Before the shared VPS deployment, configure a random `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`, HTTPS, trusted hosts, cookies, backup/recovery, static/media storage, rate limiting and logs; follow instructor-provided Docker/Nginx/DB/subdomain details. Do **not** deploy the development server publicly.
