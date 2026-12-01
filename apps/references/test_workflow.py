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


    def test_published_api_search_tree_and_detail(self):
        from apps.core.sections.models import Section
        Section.objects.update_or_create(key="references", defaults={"enabled": True})
        self.rows[-1]["synonyms"] = ["Системная инфекция"]
        dataset = self.load()
        dataset.import_report["source_rights_verified"] = True
        dataset.save(update_fields=["import_report"])
        self.revision.status = RevisionRecord.Status.PUBLISHED
        self.revision.save(update_fields=["status"])
        self.material.published = True
        self.material.save()
        url = "/references/icd-10/api/nodes/"
        root = self.client.get(url)
        self.assertEqual(root.status_code, 200)
        self.assertEqual([x["key"] for x in root.json()["results"]], ["chapter"])
        children = self.client.get(url, {"parent": "a"}).json()["results"]
        self.assertEqual([x["key"] for x in children], ["b"])
        results = self.client.get(url, {"q": "А41.9"}).json()["results"]
        self.assertEqual(results[0]["key"], "b")
        self.assertTrue(results[0]["is_codable"])
        synonyms = self.client.get(url, {"q": "системная инфекция"}).json()["results"]
        self.assertEqual([x["key"] for x in synonyms], ["b"])
        self.assertEqual(synonyms[0]["title"], self.rows[-1]["title"])
        detail = self.client.get("/references/icd-10/api/detail/", {"key": "b"})
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.json()["parent"], "a")
        self.assertEqual(self.client.get("/references/icd-10/api/detail/", {"key": "unknown"}).status_code, 404)
        self.material.clinical_blocked = True
        self.material.save()
        self.assertEqual(self.client.get(url).status_code, 404)


    def test_codability_approval_requires_validator_and_preserves_tree(self):
        from django.contrib.auth import get_user_model
        from django.urls import reverse
        from apps.relations.editorial import RevisionEvent
        dataset = self.load()
        user = get_user_model().objects.create_user(username="icd-editor", password="test")
        self.client.force_login(user)
        url = reverse("pulse_icd10_codability")
        payload = {"dataset": dataset.pk, "approved_ids": "a", "evidence": "Synthetic test", "confirmed": "on"}
        self.assertIn(self.client.post(url, payload).status_code, (302, 403))
        self.assertTrue(dataset.nodes.get(identity__key="b").is_codable)
        user.is_staff = True
        user.is_superuser = True
        user.save()
        self.client.force_login(user)
        invalid = dict(payload, approved_ids="chapter")
        self.assertEqual(self.client.post(url, invalid).status_code, 200)
        self.assertTrue(dataset.nodes.get(identity__key="b").is_codable)
        self.assertEqual(self.client.post(url, payload).status_code, 302)
        dataset.refresh_from_db()
        parent = dataset.nodes.get(identity__key="a")
        child = dataset.nodes.get(identity__key="b")
        self.assertTrue(parent.is_codable)
        self.assertFalse(parent.is_leaf)
        self.assertFalse(child.is_codable)
        self.assertTrue(child.is_leaf)
        self.assertEqual(child.parent_id, parent.pk)
        self.assertTrue(dataset.import_report["codability_verified"])
        self.assertEqual(dataset.import_report["codable"], 1)
        self.assertTrue(RevisionEvent.objects.filter(revision=self.revision, actor=user).exists())
        self.revision.status = RevisionRecord.Status.REVIEW
        self.revision.save(update_fields=["status"])
        self.assertEqual(self.client.post(url, dict(payload, approved_ids="b")).status_code, 200)
        parent.refresh_from_db()
        self.assertTrue(parent.is_codable)


    def test_quality_report_counts_permissions_and_no_mutation(self):
        from django.contrib.auth import get_user_model
        from django.urls import reverse
        dataset = self.load()
        original_report = dict(dataset.import_report)
        user = get_user_model().objects.create_user(username="report-reader", password="test")
        self.client.force_login(user)
        url = reverse("pulse_icd10_report")
        self.assertIn(self.client.get(url, {"dataset": dataset.pk}).status_code, (302, 403))
        user.is_staff = True
        user.is_superuser = True
        user.save()
        self.client.force_login(user)
        response = self.client.get(url, {"dataset": dataset.pk})
        self.assertEqual(response.status_code, 200)
        report = dict(response.context["report"])
        self.assertEqual(report["Всего записей"], 3)
        self.assertEqual(report["Классы"], 1)
        self.assertEqual(report["Блоки"], 0)
        self.assertEqual(report["Рубрики"], 1)
        self.assertEqual(report["Подрубрики"], 1)
        self.assertEqual(report["Конечные записи"], 1)
        self.assertEqual(report["Допустимые коды"], 1)
        self.assertEqual(report["Количество совпадает с отчётом импорта"], "Да")
        self.assertEqual(report["Права проверены"], "Нет")
        self.assertEqual(report["Допустимость кодирования проверена"], "Нет")
        self.assertEqual(report["Полнота относительно официального источника"], "Не подтверждена автоматически")
        dataset.refresh_from_db()
        self.assertEqual(dataset.import_report, original_report)
        self.assertEqual(dataset.nodes.count(), 3)
        dataset.import_report = dict(original_report, nodes=4)
        dataset.save(update_fields=["import_report"])
        response = self.client.get(url, {"dataset": dataset.pk})
        self.assertEqual(dict(response.context["report"])["Количество совпадает с отчётом импорта"], "Нет")
        response = self.client.get(url, {"dataset": dataset.pk + 100000})
        self.assertIsNone(response.context["report"])
