"""Copy an archived classification into a new editorial draft."""
from copy import deepcopy
from django.db import transaction
from django.core.exceptions import ValidationError
from apps.relations.editorial import RevisionRecord
from .models import ICD10Dataset, ICD10Node


@transaction.atomic
def clone_dataset(source, target):
    target = RevisionRecord.objects.select_for_update().get(pk=target.pk)
    if (source.status != RevisionRecord.Status.ARCHIVED or
        target.status != RevisionRecord.Status.DRAFT or
        target.restored_from_id != source.pk or
        (source.namespace, source.material_id) != (target.namespace, target.material_id)):
        raise ValidationError("Недопустимое восстановление классификатора.")
    old = ICD10Dataset.objects.get(revision=source)
    report = deepcopy(old.import_report)
    for key in ("source_rights_evidence", "source_rights_verified_by", "source_rights_verified_at"):
        report.pop(key, None)
    report.update(source_rights_verified=False, restored_from_dataset=old.pk)
    new = ICD10Dataset.objects.create(revision=target, source_url=old.source_url,
        source_edition=old.source_edition, effective_date=old.effective_date,
        source_sha256=old.source_sha256, import_report=report)
    originals = list(old.nodes.all())
    fields = ("identity_id", "code", "normalized_code", "title", "kind", "position",
              "is_leaf", "is_codable", "notes", "inclusions", "exclusions",
              "cross_references", "synonyms")
    copies = [ICD10Node(dataset=new, **{field: deepcopy(getattr(node, field))
        for field in fields}) for node in originals]
    ICD10Node.objects.bulk_create(copies, batch_size=1000)
    mapping = {old_node.pk: new_node.pk for old_node, new_node in zip(originals, copies)}
    for old_node, new_node in zip(originals, copies):
        if old_node.parent_id:
            new_node.parent_id = mapping[old_node.parent_id]
    ICD10Node.objects.bulk_update(copies, ["parent"], batch_size=1000)
    return new
