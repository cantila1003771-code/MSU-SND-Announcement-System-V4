# MSU SND V4 — Reference-Matched Design

This project was rebuilt from your uploaded working source ZIP; templates and CSS are edited directly (not a standalone mockup). The design follows your three uploaded reference screenshots. Some small differences may remain due to actual data and screen resolution.

## Install/replace on Windows

1. **Back up** your currently working `C:\xampp\htdocs\MSU-SND-Announcement-System-V4` folder first.
2. Stop the server with `Ctrl+C`.
3. Unzip this project and copy/replace the source into your existing project directory, **but preserve your current `db.sqlite3`, `.env`, any `media/` uploads and other private configuration**. The ZIP deliberately excludes those.
4. From a VS Code terminal with your original `.venv` activated, run `python manage.py check` and `python manage.py runserver`. (Only use `python manage.py migrate` if Django reports migrations not applied.)
5. Visit `http://127.0.0.1:8000/` and press **Ctrl+F5** for a hard refresh.

## Changes

- New university maroon/gold header, curved gold page accents and clean white backgrounds.
- Landing page photo background and three feature cards.
- Centered personnel login card on a maroon campus photo.
- Compact public announcement listing with burgundy megaphone thumbnails, yellow category badges and audience filter.
- Two-column announcement detail page with document attachment box.
- Fixed maroon left sidebar, yellow active navigation, status cards and dashboard quick actions.
- Consistent forms, tables, responsive behavior, and accessible controls.
- Updated recent-submission list includes real submitted-by names and rejected count, using existing model data.
- No changes to Django models, migrations, authentication, workflow or SMTP settings.

### Reference image note
The campus backgrounds and emblem were **cropped from the mockup screenshots you supplied** for visual reference. These are *illustrative assets*, not verified photographs of the actual campus or an authenticated official university seal. Replace `static/images/campus-reference.jpg`, `login-campus-reference.jpg`, and `reference-emblem.png` with approved official images for an official release.

### Settings

Your Gmail credentials and database contents are not in this ZIP. Existing PowerShell environment variables still apply only to the terminal session that set them; configure them again if needed. The app continues to work with SQLite when `MYSQL_DATABASE` is unset; for the course MySQL deployment use MySQL 8+ or MariaDB 10.5+ as your installed Django version permits.
