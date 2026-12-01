"""Transactional import of normalized ICD-10 records into an existing draft."""
import hashlib
import json
from django.db import transaction
from django.core.exceptions import ValidationError
from apps.relations.editorial import RevisionRecord
from .icd10 import ICDEntry, normalize_code, validate_tree
from .models import Reference, ICD10Dataset, ICD10Identity, ICD10Node


@transaction.atomic
def import_icd10(*, revision_id, source_url, source_edition, source_bytes,
                 effective_date=None):
    """Import UTF-8 JSON array; no publication or source-rights approval implied."""
    revision = RevisionRecord.objects.select_for_update().get(pk=revision_id)
    if revision.namespace != "references" or revision.status != RevisionRecord.Status.DRAFT:
        raise ValidationError("Import requires a draft reference revision.")
    if not Reference.objects.filter(pk=revision.material_id, slug="icd-10").exists():
        raise ValidationError("Revision must belong to ICD-10.")
    if not source_url or not source_edition:
        raise ValidationError("Source URL and edition are required.")
    digest = hashlib.sha256(source_bytes).hexdigest()
    rows = json.loads(source_bytes.decode("utf-8-sig"))
    if not isinstance(rows, list):
        raise ValueError("Expected a JSON array.")
    entries = []
    for row in rows:
        if type(row.get("is_codable")) is not bool:
            raise ValueError("Explicit boolean is_codable required.")
        entries.append(ICDEntry(key=row["key"], code=row["code"], title=row["title"],
                                kind=row["kind"], parent_key=row.get("parent_key"),
                                is_codable=row["is_codable"]))
    leaves = validate_tree(entries)
    existing = ICD10Dataset.objects.filter(revision=revision).first()
    if existing:
        if (existing.source_sha256, existing.source_url, existing.source_edition,
            existing.effective_date) == (digest, source_url, source_edition, effective_date):
            return existing
        raise ValidationError("Use a new draft revision for a different import.")
    dataset = ICD10Dataset(revision=revision, source_url=source_url,
                           source_edition=source_edition, source_sha256=digest,
                           effective_date=effective_date,
                           import_report={"nodes": len(entries), "leaves": len(leaves),
                                          "codable": sum(e.is_codable for e in entries),
                                          "source_rights_verified": False,
                                          "source_additional_codes": {row["key"]: row["source_additional_code"]
                                              for row in rows if row.get("source_additional_code") is not None}})
    dataset.full_clean()
    dataset.save()
    ICD10Identity.objects.bulk_create(
        [ICD10Identity(key=e.key) for e in entries], ignore_conflicts=True)
    identities = ICD10Identity.objects.in_bulk([e.key for e in entries], field_name="key")
    nodes = []
    for position, (entry, row) in enumerate(zip(entries, rows)):
        extras = {}
        for field in ("inclusions", "exclusions", "cross_references", "synonyms"):
            value = row.get(field, [])
            if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
                raise ValueError(f"Invalid {field}: {entry.key}")
            extras[field] = value
        node = ICD10Node(dataset=dataset, identity=identities[entry.key],
                         code=entry.code, normalized_code=normalize_code(entry.code),
                         title=entry.title, kind=entry.kind, position=position,
                         is_leaf=entry.key in leaves, is_codable=entry.is_codable,
                         notes=row.get("notes", ""), **extras)
        node.clean_fields(exclude=["parent"])
        nodes.append(node)
    ICD10Node.objects.bulk_create(nodes, batch_size=1000)
    by_key = dict(zip((e.key for e in entries), nodes))
    for entry, node in zip(entries, nodes):
        if entry.parent_key is not None:
            node.parent_id = by_key[entry.parent_key].pk
    ICD10Node.objects.bulk_update(nodes, ["parent"], batch_size=1000)
    return dataset
