MSU SND ANNOUNCEMENT SYSTEM — DESIGN & BRANDING ENHANCEMENT

Purpose: The user-facing website will say “MSU SND Announcement System” or “Announcement System”, not “V4”. This patch also includes the design enhancement updates for responsive styling, dashboard controls, mobile navigation, and improved forms.

INSTALL (Windows)
1. Back up the entire working project folder and your MySQL database. Stop the Django server (Ctrl+C).
2. Extract this ZIP. Copy the files and folders INSIDE it to your existing Django project at C:\xampp\htdocs\MSU-SND-Announcement-System-V4. Merge subfolders and replace matching files.
3. Do NOT delete or replace .venv, .git, .env, media, db.sqlite3, or MySQL backups. This patch contains none of those.
4. Run START_ANNOUNCEMENT_SYSTEM.bat (uses your existing internal start_v4.ps1), OR continue using your existing working MySQL-configured PowerShell terminal with: python manage.py runserver --insecure.
5. Visit http://127.0.0.1:8000 and hard refresh (Ctrl+Shift+R). Check the homepage, personnel login, dashboard header, and mobile page.
6. IMPORTANT: The local project folder and start_v4.ps1 keep their older internal names so existing paths/settings remain compatible. They are not displayed in the website.

NOTES
- No database models or migrations are changed by this patch.
- This is a website branding/design patch; earlier Word/PDF submissions mentioning V4 are not edited here.
- Keep your Git history and verify live MySQL/database connection as usual.
- Do not use runserver --insecure for public production deployment.
- Verify permission to use university logos and photographs before public deployment.
