from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError, PermissionDenied
from .editorial import RevisionRecord
from .services import transition_revision
class EditorialTests(TestCase):
    def setUp(self):
        self.actor = get_user_model().objects.create_superuser(username="reviewer", password="test-only")
        self.r = RevisionRecord.objects.create(namespace="calculators", material_id=1, version="1.0", author=self.actor)
    def test_review(self):
        transition_revision(self.r.pk, "review", self.actor)
        result = transition_revision(self.r.pk, "validated", self.actor)
        self.assertEqual(result.reviewer, self.actor)
        self.assertIsNotNone(result.validated_at)
    def test_no_skip(self):
        with self.assertRaises(ValidationError):
            transition_revision(self.r.pk, "validated", self.actor)
    def test_no_permission(self):
        actor = get_user_model().objects.create_user(username="ordinary")
        with self.assertRaises(PermissionDenied):
            transition_revision(self.r.pk, "review", actor)

    def test_publish_replaces_previous(self):
        from apps.calculators.models import Calculator
        from .services import publish_revision
        material = Calculator.objects.get(slug="gcs")
        for version in ("1.1", "1.2"):
            r = RevisionRecord.objects.create(namespace="calculators", material_id=material.pk, version=version, author=self.actor, snapshot={"title":"GCS "+version,"description":"Описание"})
            with self.assertRaises(ValidationError):
                publish_revision(r.pk, self.actor)
            transition_revision(r.pk, "review", self.actor)
            transition_revision(r.pk, "validated", self.actor)
            publish_revision(r.pk, self.actor)
        self.assertEqual(RevisionRecord.objects.get(namespace="calculators", material_id=material.pk, version="1.1").status, "archived")
        material.refresh_from_db()
        self.assertEqual(material.title, "GCS 1.2")

    def test_create_numbered_revision(self):
        from apps.calculators.models import Calculator
        from .services import create_revision
        material = Calculator.objects.get(slug="gcs")
        self.r.delete()  # Remove the unrelated draft created by setUp.
        r = create_revision("calculators", material.pk, "minor", self.actor, {}, "Техническое описание", "Публичное описание")
        self.assertEqual(r.version, "1.0.0")
        self.assertEqual(r.changelog_public, "Публичное описание")
        with self.assertRaises(ValidationError):
            create_revision("calculators", material.pk, "patch", self.actor, {}, "Описание")
        r.status = "archived"
        r.save()
        next_r = create_revision("calculators", material.pk, "minor", self.actor, {}, "Дополнение")
        self.assertEqual(next_r.version, "1.1.0")

    def test_restore_and_audit(self):
        from apps.calculators.models import Calculator
        from .services import create_revision, restore_revision, publish_revision
        self.r.delete()
        material = Calculator.objects.get(slug="gcs")
        first = create_revision("calculators", material.pk, "minor", self.actor, {"title":"First","description":""}, "First")
        transition_revision(first.pk, "review", self.actor)
        transition_revision(first.pk, "validated", self.actor)
        publish_revision(first.pk, self.actor)
        second = create_revision("calculators", material.pk, "minor", self.actor, {"title":"Second","description":""}, "Second")
        transition_revision(second.pk, "review", self.actor)
        transition_revision(second.pk, "validated", self.actor)
        publish_revision(second.pk, self.actor)
        restored = restore_revision(first.pk, "patch", self.actor, "Restore")
        self.assertEqual(restored.version, "1.1.1")
        self.assertEqual(restored.status, "draft")
        self.assertEqual(restored.snapshot, first.snapshot)
        self.assertEqual(list(first.events.values_list("new_status", flat=True)), ["draft","review","validated","published","archived"])
        material.refresh_from_db()
        self.assertEqual(material.title, "Second")

    def test_block_and_replace(self):
        from apps.calculators.models import Calculator
        from .services import create_revision, publish_revision, block_revision
        self.r.delete()
        material = Calculator.objects.get(slug="gcs")
        first = create_revision("calculators", material.pk, "minor", self.actor, {"title":"First","description":""}, "First")
        transition_revision(first.pk, "review", self.actor)
        transition_revision(first.pk, "validated", self.actor)
        publish_revision(first.pk, self.actor)
        block_revision(first.pk, self.actor, "Clinical error")
        material.refresh_from_db()
        self.assertEqual(material.effective_status, "blocked")
        second = create_revision("calculators", material.pk, "minor", self.actor, {"title":"Fixed","description":""}, "Fix")
        transition_revision(second.pk, "review", self.actor)
        transition_revision(second.pk, "validated", self.actor)
        with self.assertRaises(ValidationError):
            publish_revision(second.pk, self.actor)
        publish_revision(second.pk, self.actor, unblock_reason="Verified correction")
        material.refresh_from_db()
        first.refresh_from_db()
        self.assertEqual(material.effective_status, "available")
        self.assertEqual(first.status, "blocked")
        self.assertEqual(material.title, "Fixed")
