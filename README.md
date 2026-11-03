# MSU SND Announcement System V4 — Django + Gmail SMTP

**New version:** SSC Officer removed. Only **Administrator, Staff, Faculty** log in; **Students and Visitors** use the public announcement portal.

## Included
- Maroon/yellow/white responsive public portal and personnel dashboards
- Account management by Admin, role-based access, categories, search, audience targeting
- Staff/Faculty submit → Admin approves, rejects, requests revisions, or publishes
- Drafts, archive, versions, activity log, in-app notifications, secure attachment downloads
- Gmail SMTP notification integration for submission, review, and publication to relevant **registered personnel**

## Windows setup (Python 3.11+ recommended)
1. Extract ZIP and open the folder containing `manage.py` in VS Code.
2. `py -m venv .venv`
3. ` .\.venv\Scripts\Activate.ps1 ` (PowerShell)
4. `python -m pip install -r requirements.txt`
5. For MySQL, start XAMPP MySQL and run `mysql_setup.sql` in phpMyAdmin after replacing the sample password.
6. Set environment variables as shown in `.env.example`. **Do not commit secrets.** If MySQL is not ready, omit `MYSQL_DATABASE` and SQLite will be used.
7. `python manage.py migrate`
8. `python manage.py seed_categories`
9. `python manage.py createsuperuser`
10. `python manage.py runserver`
11. Open `http://127.0.0.1:8000/` and personnel login at `/login/`.

## Gmail SMTP configuration
1. Create/choose a Gmail account controlled by your school or project group.
2. If available, enable 2-Step Verification and create a Google **App Password** for the sender account. Google Workspace may require administrator approval.
3. Set `EMAIL_HOST_USER` to the sender address, `EMAIL_HOST_PASSWORD` to the App Password, and `EMAIL_NOTIFICATIONS_ENABLED=1`.
4. SMTP host is `smtp.gmail.com`, port `587`, TLS enabled. Internet access required.
5. To test without sending real email, set `DJANGO_EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend` and `EMAIL_NOTIFICATIONS_ENABLED=1`; notifications print to the server console.
6. For production, use a proper mail service with retries and queueing. This version sends after DB commit and logs delivery failures; it does not guarantee delivery. Gmail may impose sending limits.

**Who gets email?** Admins receive new submission notices. Authors receive review outcomes. Registered personnel whose roles can see a newly published announcement receive publication notices. Students and visitors have no accounts and **do not receive emails**; a separate opt-in subscription feature would be needed.

## Test
`python manage.py check`
`python manage.py test`

## Important notes
- This is a **new database installation**. Existing V3 data with SSC accounts requires a separate migration/data cleanup plan.
- Keep `DJANGO_DEBUG=0`, configure HTTPS and secrets, and review `python manage.py check --deploy` before production.
- MySQL integration and SMTP delivery need local testing.
