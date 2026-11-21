MSU SND ANNOUNCEMENT SYSTEM — REAL HOMEPAGE CODE UPDATE
=====================================================

This is ACTUAL Django template/CSS code, not an image mockup.

Files to merge into the existing V4 folder:
  templates/base.html
  templates/announcements/home.html
  static/css/home-landing.css
  static/images/msu-snd-official-logo.png
  static/images/landing-gate-reference.jpg
  announcements/tests.py (optional, adds 3 homepage tests)

What changed:
- Public homepage rebuilt to match the white navigation, maroon hero, gold
  buttons, campus-gate visual and three-column announcement cards.
- Actual official MSU SND logo from your uploaded JPG is used.
- UI uses the public branding 'MSU SND Announcement System' (no V4).
- Announcement cards are DATABASE DRIVEN and retain the visibility rules.
- Mobile responsive layout maintained. Other dashboards and the database
  schema are intentionally unaffected.

PHOTO NOTE:
The hero gate graphic is cropped from the user-provided AI design reference.
It is NOT verified as an authentic campus photograph. Replace only
static/images/landing-gate-reference.jpg with an approved real campus photo
of the same filename before an official public launch if authenticity matters.
The HEADER EMBLEM is taken from your actual uploaded 'MSU SND LOGO.jpg'.

INSTALL IN WINDOWS:
1. Back up C:\xampp\htdocs\MSU-SND-Announcement-System-V4 and the MySQL DB.
2. Stop Django server in the terminal (Ctrl+C).
3. Extract this ZIP. Copy the files/folders INSIDE it into your existing
   C:\xampp\htdocs\MSU-SND-Announcement-System-V4 folder.
   Choose Replace for matching files. Do not remove .env, .venv, .git, media,
   db.sqlite3, or any MySQL data.
4. Open VS Code and reuse a terminal with the MYSQL_* env variables set.
   Verify MySQL with the command you used previously.
5. python manage.py check
6. python manage.py runserver --insecure  (local use only, DEBUG=False)
7. Hard refresh in Chrome: Ctrl+Shift+R, http://127.0.0.1:8000/

NO migrations, schema modifications, new accounts, or fake announcements.

If the homepage is missing the gate image or stylesheet, ensure that
static/css/home-landing.css and static/images/landing-gate-reference.jpg
are at the exact paths shown above.
