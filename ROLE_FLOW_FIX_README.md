# MSU SND V4 — Role-Flow Fixed Edition

This ZIP is an updated copy of your **reference-design Django project**. The maroon, gold, white, campus backgrounds, cards, and sidebar are preserved. It corrects the login/dashboard role flow.

## What was wrong

1. An existing `createsuperuser` account could have `role='staff'` because `staff` was the custom User model's default value. Django still treated it as a superuser, but the template printed "Staff Portal".
2. The three roles shared one generic `dashboard.html`, which looked like the Administrator dashboard.
3. On public pages, authenticated personnel were sometimes shown the workspace sidebar; and old superusers with staff role could be left out of admin email notifications.

## Correct navigation

- **Administrator**: `/login/` → `/dashboard/` → `/dashboard/admin/`. Full global counts, all announcements, users, categories, approvals, audit logs.
- **Staff**: `/login/` → `/dashboard/` → `/dashboard/staff/`. Staff dashboard, *My Submissions*, *Announcements for Me*, notification inbox. Cannot manage users, categories, approvals, or publish directly.
- **Faculty**: `/login/` → `/dashboard/` → `/dashboard/faculty/`. Faculty dashboard, *My Submissions*, *Announcements for Me*, notification inbox. Cannot manage users, categories, approvals, or publish directly.
- **Students and visitors**: public homepage and public announcements, no login required.

All role-specific pages perform server-side permission checks. A user visiting another role's dashboard receives HTTP 403.

## Applying to your existing running setup

1. Stop the server with `Ctrl+C`.
2. **Back up** your old project directory.
3. Extract this ZIP and copy the project source into `C:\xampp\htdocs\MSU-SND-Announcement-System-V4`.
4. **Keep your existing** `.venv`, `db.sqlite3`, `media` and `.env` files, and any configured Gmail environment variables. **Do not overwrite/delete them**. (The ZIP contains none of those files.)
5. In VS Code PowerShell with `.venv` active:

   ```powershell
   python manage.py check
   python manage.py sync_admin_roles
   python manage.py test announcements
   python manage.py runserver
   ```

`sync_admin_roles` is an optional one-time repair which sets `role='admin'` for your existing Django superusers; it does **not** change passwords. The UI works correctly even without running this command because effective roles are checked at runtime.

The fix introduces **no model schema changes, no new migrations**, and **no change to Gmail SMTP configuration**. No new Django installation or database reset is required.

### Creating Staff / Faculty accounts

Create the Administrator with `python manage.py createsuperuser`, then create Staff and Faculty through **Admin → Users → Add Account**. **Do not use `createsuperuser` for Staff or Faculty**: superuser privileges always mean Administrator, regardless of the text stored in `role`.

### Testing scope

Includes role-routing and access-control regression tests in `announcements/tests.py`. Source files are syntax checked; run the Django tests on your Windows computer with the installed dependencies. For this artifact, Django was unavailable in the build container, so live end-to-end tests could not be executed here.
