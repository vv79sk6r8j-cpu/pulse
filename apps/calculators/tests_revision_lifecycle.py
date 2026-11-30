import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied, ValidationError
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.calculators.editor import DEFAULT_TEXTS
from apps.calculators.models import Calculator, CalculatorArtifact
from apps.relations.editorial import RevisionRecord
from apps.relations.services import (
    create_revision, transition_revision, publish_revision, restore_revision, edit_revision,
)

S = RevisionRecord.Status


class CalculatorLifecycleTests(TestCase):
    def setUp(self):
        self.actor = get_user_model().objects.create_superuser(username="lifecycle", password="test")
        self.material = Calculator.objects.get(legacy_key="qSOFA")
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        settings = override_settings(CALCULATOR_ARTIFACT_ROOT=directory.name)
        settings.enable()
        self.addCleanup(settings.disable)
        self.url = reverse("material-calculators", kwargs={"slug": self.material.slug})

    def candidate(self, marker, payload, commit):
        digest = hashlib.sha256(payload).hexdigest()
        target = self.root / digest / "bundle.js"
        target.parent.mkdir()
        target.write_bytes(payload)
        CalculatorArtifact.objects.create(calculator=self.material, sha256=digest, git_commit=commit, ci_run=1)
        revision = create_revision("calculators", self.material.pk, "patch", self.actor,
            {"title": self.material.title, "description": "",
             "calculator_texts": {**DEFAULT_TEXTS, "respLabel": marker},
             "calculator_artifact": {"sha256": digest, "git_commit": commit}}, marker)
        return revision, target

    def validate(self, revision):
        transition_revision(revision.pk, S.REVIEW, self.actor)
        transition_revision(revision.pk, S.VALIDATED, self.actor)

    def test_replace_and_restore(self):
        first, _ = self.candidate("FIRST_MARKER", b"first", "a" * 40)
        self.validate(first)
        publish_revision(first.pk, self.actor)
        self.assertContains(self.client.get(self.url), "FIRST_MARKER")
        second, target = self.candidate("SECOND_MARKER", b"second", "b" * 40)
        self.assertNotContains(self.client.get(self.url), "SECOND_MARKER")
        self.validate(second)
        with self.assertRaises(ValidationError):
            edit_revision(second.pk, self.actor, second.snapshot, "changed")
        outsider = get_user_model().objects.create_user(username="outsider")
        with self.assertRaises(PermissionDenied):
            publish_revision(second.pk, outsider)
        target.write_bytes(b"corrupt")
        with self.assertRaises(ValidationError):
            publish_revision(second.pk, self.actor)
        self.assertContains(self.client.get(self.url), "FIRST_MARKER")
        first.refresh_from_db()
        self.assertEqual(first.status, S.PUBLISHED)
        target.write_bytes(b"second")
        publish_revision(second.pk, self.actor)
        first.refresh_from_db()
        self.assertEqual(first.status, S.ARCHIVED)
        self.assertContains(self.client.get(self.url), "SECOND_MARKER")
        restored = restore_revision(first.pk, "patch", self.actor, "Restore first")
        self.assertEqual(restored.snapshot, first.snapshot)
        self.assertNotEqual(restored.version, first.version)
        with self.assertRaises(ValidationError):
            publish_revision(restored.pk, self.actor)
        self.validate(restored)
        publish_revision(restored.pk, self.actor)
        self.assertContains(self.client.get(self.url), "FIRST_MARKER")
        second.refresh_from_db()
        self.assertEqual(second.status, S.ARCHIVED)
        self.assertEqual(RevisionRecord.objects.filter(namespace="calculators",
            material_id=self.material.pk, status=S.PUBLISHED).count(), 1)
