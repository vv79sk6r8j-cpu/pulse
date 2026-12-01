"""Atomic import of a curated regional tariff dataset into an existing draft."""
import hashlib
import json
from datetime import date

from django.core.exceptions import ValidationError
from django.db import transaction

from apps.relations.editorial import RevisionRecord
from .icd10 import normalize_code
from .models import Reference, KESRegion, KESDataset, KESGroup, KESEntry


def required_text(obj, key):
    value = obj[key]
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Missing or invalid {key}")
    return value


def parse_kes(source_bytes):
    data = json.loads(source_bytes.decode("utf-8-sig"))
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        raise ValueError("Unsupported KES schema")
    year = data["year"]
    if type(year) is not int or not 2000 <= year <= 2100:
        raise ValueError("Invalid tariff year")
    required_text(data, "source_url")
    required_text(data, "source_edition")
    required_text(data["region"], "code")
    required_text(data["region"], "title")
    groups = data["groups"]
    if not isinstance(groups, list) or not groups:
        raise ValueError("Empty groups")
    keys = set()
    for group in groups:
        key = required_text(group, "key")
        if key in keys:
            raise ValueError(f"Duplicate group: {key}")
        keys.add(key)
        for field in ("title", "source_title", "source_description"):
            required_text(group, field)
        if group["profile"] not in ("anesthesia", "intensive_care") or group["age_group"] not in ("adult", "child"):
            raise ValueError("Invalid group classification")
        start = date.fromisoformat(group["effective_from"])
        end = date.fromisoformat(group["effective_to"])
        if start > end or start.year != year or end.year != year:
            raise ValueError("Invalid tariff period")
        entries = group["entries"]
        if not isinstance(entries, list) or not entries:
            raise ValueError("Empty tariff group")
        codes = set()
        for row in entries:
            code = normalize_code(required_text(row, "code"))
            required_text(row, "title")
            if code in codes:
                raise ValueError(f"Duplicate tariff code: {key}/{code}")
            codes.add(code)
            nomenclature = row["nomenclature_codes"]
            if not isinstance(nomenclature, list) or not all(isinstance(c, str) and c.strip() for c in nomenclature):
                raise ValueError("Invalid nomenclature codes")
    return data


@transaction.atomic
def import_kes(*, revision_id, source_bytes):
    data = parse_kes(source_bytes)
    revision = RevisionRecord.objects.select_for_update().get(pk=revision_id)
    if revision.namespace != "references" or revision.status != RevisionRecord.Status.DRAFT:
        raise ValidationError("Import requires a draft reference revision.")
    if not Reference.objects.filter(pk=revision.material_id, slug="kes").exists():
        raise ValidationError("Revision must belong to KES.")
    digest = hashlib.sha256(source_bytes).hexdigest()
    existing = KESDataset.objects.filter(revision=revision).first()
    if existing:
        if existing.source_sha256 == digest:
            return existing
        raise ValidationError("Use a new draft revision for a different import.")
    region, _ = KESRegion.objects.get_or_create(code=data["region"]["code"],
                                                defaults={"title": data["region"]["title"]})
    if region.title != data["region"]["title"]:
        raise ValidationError("Region title mismatch.")
    dataset = KESDataset(revision=revision, region=region, year=data["year"],
                         source_url=data["source_url"], source_edition=data["source_edition"],
                         source_sha256=digest, import_report={
                             "groups": len(data["groups"]),
                             "entries": sum(len(g["entries"]) for g in data["groups"]),
                             "source_verified": False, "source_rights_verified": False,
                             "source_descriptions": {g["key"]: g["source_description"] for g in data["groups"]},
                         })
    dataset.full_clean()
    dataset.save()
    for position, row in enumerate(data["groups"]):
        group = KESGroup(dataset=dataset, position=position,
                         **{k: row[k] for k in ("key", "title", "profile", "age_group", "source_title")},
                         source_url=row.get("source_url", ""),
                         effective_from=date.fromisoformat(row["effective_from"]),
                         effective_to=date.fromisoformat(row["effective_to"]))
        group.full_clean()
        group.save()
        entries = []
        for i, item in enumerate(row["entries"]):
            entry = KESEntry(group=group, code=item["code"], normalized_code=normalize_code(item["code"]),
                             title=item["title"], nomenclature_codes=item["nomenclature_codes"], position=i)
            entry.clean_fields()
            entries.append(entry)
        KESEntry.objects.bulk_create(entries)
    return dataset
