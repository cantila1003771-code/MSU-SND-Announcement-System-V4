from django.core.management.base import BaseCommand
from announcements.models import Category

class Command(BaseCommand):
    help = 'Create the default announcement categories.'

    def handle(self, *args, **options):
        for name in ('Academic', 'Memorandum', 'Events', 'General'):
            Category.objects.get_or_create(name=name)
        self.stdout.write(self.style.SUCCESS('Default categories are ready.'))
