import os
from django.core.management.base import BaseCommand, CommandError
from django.core.exceptions import ValidationError
from django.db import transaction
from apps.calculators.scale_registry import SCALE_KEYS
from apps.calculators.scale_import import import_scale

class Command(BaseCommand):
    def add_arguments(self, parser):
        parser.add_argument("run_id", type=int)
        parser.add_argument("commit")

    @transaction.atomic
    def handle(self, *args, **options):
        try:
            for key in SCALE_KEYS:
                artifact = import_scale(key, options["run_id"], options["commit"], os.environ.get("PULSE_IMPORT_TOKEN"))
                self.stdout.write(f"{key}: {artifact.pk}")
        except ValidationError as exc:
            raise CommandError(str(exc)) from exc
