# Setup and QA Checklist — V4

- [ ] Python/Django dependencies installed
- [ ] MySQL configured (or SQLite for initial test)
- [ ] Django migrate and seed_categories succeed
- [ ] Administrator account created
- [ ] Staff/Faculty accounts created; SSC is not a selectable role
- [ ] Staff/Faculty can submit but cannot publish
- [ ] Admin can approve, reject, request revision, and publish
- [ ] Public visitors cannot view staff/faculty-only announcements
- [ ] Gmail sender and App Password configured using environment variables
- [ ] Email notification enabled and test mail received
- [ ] Search, attachments, version history, audit logs, archive checked
- [ ] `python manage.py test` passes
- [ ] Production HTTPS, secrets, backups and rate limits reviewed
