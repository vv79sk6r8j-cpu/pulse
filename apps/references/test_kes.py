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


    def test_unverified_dataset_cannot_enter_review(self):
        from django.contrib.auth import get_user_model
        from apps.relations.services import transition_revision
        actor = get_user_model().objects.create_superuser(username="kes-validator", password="test")
        with self.assertRaises(ValidationError):
            transition_revision(self.revision.pk, RevisionRecord.Status.REVIEW, actor)
        import_kes(revision_id=self.revision.pk, source_bytes=self.raw)
        with self.assertRaises(ValidationError):
            transition_revision(self.revision.pk, RevisionRecord.Status.REVIEW, actor)
        self.revision.refresh_from_db()
        self.assertEqual(self.revision.status, RevisionRecord.Status.DRAFT)

    def test_draft_and_closed_region_not_public(self):
        from django.http import Http404
        from django.test import RequestFactory
        from apps.references.views import kes_page
        from apps.core.sections.models import Section
        Section.objects.update_or_create(key="references", defaults={"enabled": True})
        dataset = import_kes(revision_id=self.revision.pk, source_bytes=self.raw)
        material = Reference.objects.get(pk=self.revision.material_id)
        with self.assertRaises(Http404):
            kes_page(RequestFactory().get("/references/kes/"), material)
        self.assertFalse(dataset.region.enabled)

    def test_verification_requires_permission(self):
        from django.contrib.auth import get_user_model
        from django.urls import reverse
        dataset = import_kes(revision_id=self.revision.pk, source_bytes=self.raw)
        actor = get_user_model().objects.create_user(username="kes-reader", password="test")
        self.client.force_login(actor)
        response = self.client.post(reverse("pulse_kes_verify"), {
            "dataset": dataset.pk, "evidence": "Test", "source_confirmed": "on", "rights_confirmed": "on"})
        self.assertIn(response.status_code, (302, 403))
        dataset.refresh_from_db()
        self.assertFalse(dataset.import_report["source_verified"])


    def test_profile_and_age_filters(self):
        from apps.references.views import kes_groups
        dataset = import_kes(revision_id=self.revision.pk, source_bytes=self.raw)
        for profile, age, expected in [
            ("anesthesia", "adult", 24), ("anesthesia", "child", 27),
            ("intensive_care", "adult", 11), ("intensive_care", "child", 9),
        ]:
            with self.subTest(profile=profile, age=age):
                groups = kes_groups(dataset, profile, age, "")
                self.assertEqual(sum(len(entries) for _, entries in groups), expected)
                self.assertTrue(all(g.profile == profile and g.age_group == age for g, _ in groups))

    def test_search_across_groups_and_normalization(self):
        from apps.references.views import kes_groups
        dataset = import_kes(revision_id=self.revision.pk, source_bytes=self.raw)
        def search(query):
            return [entry for _, entries in kes_groups(dataset, "anesthesia", "child", query) for entry in entries]
        self.assertTrue(any(e.code == "нК0392" for e in search("нk0392")))
        self.assertTrue(any(e.code == "211184" for e in search("211184")))
        self.assertTrue(any(e.code == "211184" for e in search("СЕПСИС")))
        self.assertTrue(any("B01.003.004.002" in [code.replace("В", "B") for code in e.nomenclature_codes] for e in search("В01.003.004.002")))
        self.assertEqual(search("zzzz-no-such-tariff"), [])
