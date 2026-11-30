from django.core.management.base import BaseCommand
from apps.core.roles import sync_editorial_roles

class Command(BaseCommand):
    help = "Create or reset the three managed PULSE editorial groups to their baseline permissions."
    def handle(self,*args,**options):
        sync_editorial_roles()
        self.stdout.write(self.style.SUCCESS("PULSE editorial groups synchronized"))
