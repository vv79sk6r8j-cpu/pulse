from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.core.exceptions import ValidationError
from django.db import transaction

from apps.calculators.models import Calculator, CalculatorArtifact
from apps.calculators.scale_registry import VERSIONED_KEYS
from apps.calculators.scale_texts import SCALE_TEXTS
from apps.calculators.editor import DEFAULT_TEXTS
from apps.calculators.artifact_storage import read_verified_bundle
from apps.relations.editorial import RevisionRecord
from apps.relations.services import create_revision


class Command(BaseCommand):
    help = "Create initial draft revisions from previously verified artifacts; never publish."

    def add_arguments(self, parser):
        parser.add_argument("run_id", type=int)
        parser.add_argument("commit")
        parser.add_argument("--actor", required=True)
        parser.add_argument("--apply", action="store_true")

    @transaction.atomic
    def handle(self, *args, **options):
        actor = get_user_model().objects.filter(username=options["actor"], is_active=True).first()
        if not actor or not actor.has_perm("relations.add_revisionrecord"):
            raise CommandError("An active authorized revision author is required.")
        artifacts = list(CalculatorArtifact.objects.filter(
            ci_run=options["run_id"], git_commit=options["commit"]
        ).order_by("calculator_id", "pk"))
        if not artifacts:
            raise CommandError("No registered artifacts for this exact build.")
        if len({a.calculator_id for a in artifacts}) != len(artifacts):
            raise CommandError("Ambiguous artifacts for this build.")
        for artifact in artifacts:
            material = Calculator.objects.select_for_update().get(pk=artifact.calculator_id)
            key = material.legacy_key
            if key not in VERSIONED_KEYS:
                raise CommandError("Unsupported calculator.")
            if RevisionRecord.objects.filter(namespace="calculators", material_id=material.pk).exists():
                self.stdout.write(f"SKIP {key}: existing revision history")
                continue
            texts = DEFAULT_TEXTS if key == "qSOFA" else SCALE_TEXTS[key]
            snapshot = {
                "title": material.title, "description": material.description,
                "calculator_texts": dict(texts),
                "calculator_artifact": {"sha256": artifact.sha256, "git_commit": artifact.git_commit},
            }
            candidate = RevisionRecord(namespace="calculators", material_id=material.pk, snapshot=snapshot)
            try:
                read_verified_bundle(candidate)
                if options["apply"]:
                    revision = create_revision("calculators", material.pk, "patch", actor, snapshot,
                        f"Первичный импорт проверенной сборки CI {artifact.ci_run}, commit {artifact.git_commit}. Клиническая валидация не проводилась.")
                    self.stdout.write(f"CREATED {key}: {revision.version} / {revision.status}")
                else:
                    self.stdout.write(f"PLAN {key}: initial draft")
            except ValidationError as exc:
                raise CommandError(str(exc)) from exc
