from django.core.management.base import BaseCommand
from announcements.models import User


class Command(BaseCommand):
    help = 'Set role=admin for existing Django superusers (no password or account changes).'

    def handle(self, *args, **options):
        changed = User.objects.filter(is_superuser=True).exclude(role=User.Role.ADMIN).update(role=User.Role.ADMIN)
        self.stdout.write(self.style.SUCCESS(
            f'Synced {changed} superuser role(s) to Administrator.'
        ))
