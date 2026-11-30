import os

from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError

from apps.calculators.github_import import import_github_artifact


class Command(BaseCommand):
    help = "Import an exact verified qSOFA build from GitHub Actions."

    def add_arguments(self, parser):
        parser.add_argument("run_id", type=int)
        parser.add_argument("commit")

    def handle(self, *args, **options):
        token = os.environ.get("PULSE_IMPORT_TOKEN")
        if not token:
            raise CommandError("PULSE_IMPORT_TOKEN is not configured.")
        try:
            artifact = import_github_artifact(options["run_id"], options["commit"], token)
        except ValidationError as exc:
            raise CommandError("; ".join(exc.messages)) from None
        self.stdout.write(self.style.SUCCESS(
            f"Registered artifact {artifact.pk}: {artifact.git_commit} / {artifact.sha256}"
        ))
