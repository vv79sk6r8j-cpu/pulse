import json
from django.test import TestCase
from django.core.exceptions import ValidationError
from apps.relations.editorial import RevisionRecord
from .models import Reference, ICD10Dataset
from .import_icd10 import import_icd10
from .restore import clone_dataset


class ICD10WorkflowTests(TestCase):
    def setUp(self):
        self.material = Reference.objects.create(slug="icd-10", title="МКБ-10")
        self.revision = RevisionRecord.objects.create(namespace="references",
            material_id=self.material.pk, version="1.0.0", snapshot={"title":"МКБ-10","description":""},
            changelog_internal="Test")
        self.rows = [
            dict(key="chapter", code="I", title="Класс", kind="chapter", is_codable=False),
            dict(key="a", code="A41", title="Другой сепсис", kind="category", parent_key="chapter", is_codable=False),
            dict(key="b", code="A41.9", title="Сепсис неуточненный", kind="subcategory", parent_key="a", is_codable=True),
        ]

    def load(self, rows=None):
        return import_icd10(revision_id=self.revision.pk, source_url="https://example.org/icd",
            source_edition="Synthetic test fixture", source_bytes=json.dumps(self.rows if rows is None else rows).encode())

    def test_import_and_idempotence(self):
        dataset = self.load()
        self.assertEqual(self.load().pk, dataset.pk)
        node = dataset.nodes.get(identity__key="b")
        self.assertEqual(node.parent.identity.key, "a")
        self.assertTrue(node.is_leaf)
        self.assertTrue(node.is_codable)
        self.assertFalse(dataset.import_report["source_rights_verified"])

    def test_invalid_import_is_atomic(self):
        self.rows[-1]["parent_key"] = "missing"
        with self.assertRaises(ValueError):
            self.load()
        self.assertFalse(ICD10Dataset.objects.filter(revision=self.revision).exists())

    def test_non_draft_rejected(self):
        self.revision.status = RevisionRecord.Status.REVIEW
        self.revision.save()
        with self.assertRaises(ValidationError):
            self.load()

    def test_restore_preserves_identity_and_requires_rights(self):
        old = self.load()
        self.revision.status = RevisionRecord.Status.ARCHIVED
        self.revision.save()
        target = RevisionRecord.objects.create(namespace="references", material_id=self.material.pk,
            version="1.0.1", restored_from=self.revision, changelog_internal="Restore")
        new = clone_dataset(self.revision, target)
        self.assertEqual(new.nodes.count(), old.nodes.count())
        self.assertEqual(new.nodes.get(identity__key="b").identity_id, old.nodes.get(identity__key="b").identity_id)
        self.assertEqual(new.nodes.get(identity__key="b").parent.dataset_id, new.pk)
        self.assertFalse(new.import_report["source_rights_verified"])

    def test_public_api_hides_draft(self):
        self.load()
        self.assertEqual(self.client.get("/references/icd-10/api/nodes/").status_code, 404)
