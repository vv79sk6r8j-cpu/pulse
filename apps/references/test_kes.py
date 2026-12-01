from django.test import TestCase

from apps.references.models import KESRegion, KESGroup, KESEntry


class KESModelTests(TestCase):
    def setUp(self):
        self.region = KESRegion.objects.create(code="78", title="Санкт-Петербург")

    def test_region_disabled_by_default(self):
        self.assertFalse(self.region.enabled)

    def test_model_constraints(self):
        self.assertIn("kes_unique_group", [c.name for c in KESGroup._meta.constraints])
        self.assertIn("kes_valid_period", [c.name for c in KESGroup._meta.constraints])
        self.assertIn("kes_unique_group_code", [c.name for c in KESEntry._meta.constraints])

    def test_multiple_nomenclature_codes(self):
        entry = KESEntry(code="нК0388", normalized_code="нк0388",
                         title="Сочетанная анестезия",
                         nomenclature_codes=["B01.003.004.011", "B01.003.004.002"])
        self.assertEqual(len(entry.nomenclature_codes), 2)


import json
from pathlib import Path
from django.core.exceptions import ValidationError
from apps.relations.editorial import RevisionRecord
from .models import Reference, KESDataset
from .import_kes import import_kes, parse_kes


class KESImportTests(TestCase):
    def setUp(self):
        self.raw = (Path(__file__).resolve().parents[2] /
                    "content/references/kes-spb-2026-draft.json").read_bytes()
        material = Reference.objects.create(slug="kes", title="КЭС")
        self.revision = RevisionRecord.objects.create(
            namespace="references", material_id=material.pk,
            version="0.1", changelog_internal="Test")

    def test_curated_dataset_and_repeat_import(self):
        dataset = import_kes(revision_id=self.revision.pk, source_bytes=self.raw)
        self.assertEqual(dataset.groups.count(), 6)
        self.assertEqual(KESEntry.objects.filter(group__dataset=dataset).count(), 71)
        self.assertFalse(dataset.region.enabled)
        self.assertFalse(dataset.import_report["source_verified"])
        self.assertEqual(import_kes(revision_id=self.revision.pk, source_bytes=self.raw).pk, dataset.pk)
        with self.assertRaises(ValidationError):
            import_kes(revision_id=self.revision.pk, source_bytes=self.raw + b" ")

    def test_duplicate_and_invalid_period(self):
        data = json.loads(self.raw)
        data["groups"][0]["entries"].append(data["groups"][0]["entries"][0])
        with self.assertRaises(ValueError):
            parse_kes(json.dumps(data).encode())
        data = json.loads(self.raw)
        data["groups"][0]["effective_to"] = "2025-12-31"
        with self.assertRaises(ValueError):
            import_kes(revision_id=self.revision.pk, source_bytes=json.dumps(data).encode())
        self.assertFalse(KESDataset.objects.exists())

    def test_non_draft_rejected(self):
        self.revision.status = RevisionRecord.Status.PUBLISHED
        self.revision.save(update_fields=["status"])
        with self.assertRaises(ValidationError):
            import_kes(revision_id=self.revision.pk, source_bytes=self.raw)
        self.assertFalse(KESDataset.objects.exists())
