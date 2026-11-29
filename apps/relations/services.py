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
