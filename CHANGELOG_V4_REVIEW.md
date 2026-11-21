# V4 source review — 2026-11-21

This is a code-only source update based on the uploaded V4 ZIP. It does not contain or replace the owner's live database, `.env`, `.venv`, `.git`, passwords, or uploads.

## Improvements
- Add category editing and guarded deletion (the database PROTECT constraint blocks deletion of a used category).
- Add secure delete-confirmation flow for never-submitted drafts, with POST and ownership checks. Submitted/published announcements must be archived; historical approval/audit records are retained.
- Enforce a submitted Staff/Faculty announcement's Administrator approval **before** publication. Only an Administrator's own draft can bypass the submission step; prevent repeated publication.
- Align newly created Django superusers with the `admin` portal role while still supporting legacy superusers.
- Add a state-only migration that tracks the new custom manager; no existing tables/records are deleted by it.
- Correct the MySQL port default/example to `3308` matching the verified workstation configuration.
- Repair one pre-existing brittle test assertion (a generic title search matched the site footer) and expand authorization/CRUD tests.
- Include a PowerShell development helper, and replace outdated XAMPP MariaDB instructions with the separate installed MySQL Server approach.

## QA achieved in isolated test environment
- Django 5.2.18 `manage.py check`: no issues
- Django `makemigrations --check --dry-run`: no pending migration changes
- Automated Django unit/integration-style tests: all passed using ephemeral SQLite, not the owner's local MySQL.

## Still to verify on the actual Windows workstation
- MySQL Server 26.10.0 connection, `migrate` and CRUD persistence on 127.0.0.1:3308
- UI quality and form interactions on desktop/tablet/mobile browsers
- Real Gmail SMTP delivery (not just a console/mock test)
- GitHub push and current repository permissions
- Cloud/VPS deployment and HTTPS (Weeks 5–8)

**Preserve original data.** Back up your current project and database before applying changes. Do not upload `.venv`, `.git`, SQLite backups or export JSON files to public repositories.
