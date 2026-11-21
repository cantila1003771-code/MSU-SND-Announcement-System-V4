MSU SND ANNOUNCEMENT SYSTEM V4 — SAFE PATCH INSTALLATION

1. Back up your existing project directory and MySQL database.
2. Stop the Django server (Ctrl+C).
3. Extract this ZIP INTO: C:\xampp\htdocs\MSU-SND-Announcement-System-V4
   Merge folders and REPLACE source-code files when Windows asks.
4. DO NOT delete the existing .venv, .git, .env, media, db.sqlite3 or backups.
   They are not included in this ZIP.
5. Open VS Code in that project folder and run in PowerShell:
      .\start_v4.ps1 -Initialize
   Enter your MySQL 'msu_snd' password when prompted.
6. Open http://127.0.0.1:8000/ and test the 3 role dashboards.
7. Read README.md and CHANGELOG_V4_REVIEW.md for more information.

Tested: 31 Django tests passed on a temporary SQLite test database.
NOT tested here: your live Windows MySQL server and real Gmail delivery.
