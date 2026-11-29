from django.db import transaction
from django.core.exceptions import PermissionDenied, ValidationError
from django.utils import timezone
from .editorial import RevisionRecord

S = RevisionRecord.Status
TRANSITIONS = {
    S.DRAFT: {S.REVIEW},
    S.CHANGES: {S.REVIEW},
    S.REVIEW: {S.CHANGES, S.VALIDATED},
}
@transaction.atomic
def transition_revision(revision_id, target, actor, notes=""):
    revision = RevisionRecord.objects.select_for_update().get(pk=revision_id)
    if target not in TRANSITIONS.get(revision.status, set()):
        raise ValidationError("Недопустимый переход статуса.")
    if not actor.has_perm("relations.change_revisionrecord"):
        raise PermissionDenied
    if target in (S.CHANGES, S.VALIDATED):
        if not actor.has_perm("relations.validate_revisionrecord"):
            raise PermissionDenied
        revision.reviewer = actor
        revision.review_notes = notes
        revision.validated_at = timezone.now() if target == S.VALIDATED else None
    else:
        revision.reviewer = None
        revision.validated_at = None
    revision.status = target
    revision.save()
    return revision

@transaction.atomic
def publish_revision(revision_id, actor):
    from django.apps import apps
    if not actor.has_perm("relations.publish_revisionrecord"):
        raise PermissionDenied
    candidate = RevisionRecord.objects.get(pk=revision_id)
    models = {"calculators":"Calculator","clinical_content":"Article","documents":"Document","pocus":"Protocol","references":"Reference"}
    if candidate.namespace not in models:
        raise ValidationError("Неизвестный тип материала.")
    material = apps.get_model(candidate.namespace, models[candidate.namespace]).objects.select_for_update().get(pk=candidate.material_id)
    revision = RevisionRecord.objects.select_for_update().get(pk=revision_id)
    if revision.status != S.VALIDATED or not revision.validated_at or not revision.reviewer_id:
        raise ValidationError("Редакция не валидирована.")
    # Only metadata of existing legacy renderers is supported at this stage.
    snapshot = revision.snapshot
    if not isinstance(snapshot, dict) or set(snapshot) != {"title", "description"}:
        raise ValidationError("Неподдерживаемый формат редакции.")
    if not material.legacy_key:
        raise ValidationError("Нет поддерживаемого компонента отображения.")
    material.title = snapshot["title"]
    material.description = snapshot["description"]
    material.published = True
    material.full_clean()
    material.save()
    RevisionRecord.objects.filter(namespace=revision.namespace, material_id=revision.material_id, status=S.PUBLISHED).update(status=S.ARCHIVED, updated_at=timezone.now())
    revision.status = S.PUBLISHED
    revision.published_at = timezone.now()
    revision.save()
    return revision
