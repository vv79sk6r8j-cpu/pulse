from django.core.exceptions import ValidationError
from django.db import transaction
from apps.relations.editorial import RevisionRecord
from .candidate_read import read_staged_candidate
from .artifact_registration import register_verified_artifact
from .models import CalculatorArtifact

@transaction.atomic
def register_staged_candidate(revision_id, identity):
    """Internal service; candidate storage must be writable only by trusted import."""
    from .models import Calculator
    candidate = RevisionRecord.objects.get(pk=revision_id)
    if candidate.namespace != "calculators":
        raise ValidationError("Неподдерживаемая редакция.")
    Calculator.objects.select_for_update().get(pk=candidate.material_id)
    revision = RevisionRecord.objects.select_for_update().get(pk=revision_id)
    manifest, payload = read_staged_candidate(revision, identity)
    from django.conf import settings
    if manifest["base_commit"] not in getattr(settings, "CALCULATOR_TRUSTED_BUILD_COMMITS", ()):
        raise ValidationError("Базовый коммит кандидата не доверен.")
    source = revision.snapshot["calculator_source_draft"]
    existing = CalculatorArtifact.objects.filter(calculator_id=revision.material_id,
        sha256=manifest["sha256"], git_commit=manifest["base_commit"]).first()
    if existing and (existing.source_sha256 != manifest["source_sha256"] or existing.source_text != source):
        raise ValidationError("Конфликт происхождения исходного кода.")
    artifact = register_verified_artifact(
        {"calculator": manifest["calculator"], "sha256": manifest["sha256"],
         "git_commit": manifest["base_commit"], "ci_run": manifest["ci_run"]},
        payload, verified_run_id=manifest["ci_run"], verified_commit=manifest["base_commit"])
    if not existing:
        artifact.source_sha256 = manifest["source_sha256"]
        artifact.source_text = source
        artifact.save(update_fields=["source_sha256", "source_text"])
    return artifact


@transaction.atomic
def attach_staged_candidate(revision_id, identity, actor):
    from django.core.exceptions import PermissionDenied
    from apps.relations.editorial import RevisionEvent
    from .models import Calculator
    if not actor.has_perms(("relations.change_revisionrecord", "calculators.change_calculator")):
        raise PermissionDenied
    candidate = RevisionRecord.objects.get(pk=revision_id)
    if candidate.namespace != "calculators":
        raise ValidationError("Неподдерживаемая редакция.")
    Calculator.objects.select_for_update().get(pk=candidate.material_id)
    revision = RevisionRecord.objects.select_for_update().get(pk=revision_id)
    artifact = register_staged_candidate(revision_id, identity)
    snapshot = dict(revision.snapshot)
    snapshot.pop("calculator_source_draft")
    snapshot["calculator_artifact"] = {"sha256": artifact.sha256, "git_commit": artifact.git_commit}
    revision.snapshot = snapshot
    from .revision_validation import validate_calculator_revision
    validate_calculator_revision(revision)
    revision.save(update_fields=["snapshot", "updated_at"])
    RevisionEvent.objects.create(revision=revision, actor=actor,
        previous_status=revision.status, new_status=revision.status,
        comment="Привязана сборка CI " + str(artifact.ci_run))
    return revision
