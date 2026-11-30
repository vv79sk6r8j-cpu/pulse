from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from apps.calculators.models import Calculator
from apps.calculators.editor import DEFAULT_TEXTS
from apps.relations.editorial import RevisionRecord
from apps.relations.services import create_revision, transition_revision, publish_revision


class CalculatorRevisionGuardTests(TestCase):
    def test_text_revision_without_artifact_cannot_replace_live_material(self):
        actor = get_user_model().objects.create_superuser(
            username="calculator-guard", password="test"
        )
        material = Calculator.objects.get(legacy_key="qSOFA")
        original_title = material.title
        self.assertTrue(material.published)
        revision = create_revision(
            "calculators", material.pk, "patch", actor,
            {"title": "Candidate", "description": "",
             "calculator_texts": dict(DEFAULT_TEXTS)},
            "Text revision without a verified artifact",
        )
        with self.assertRaises(ValidationError):
            transition_revision(revision.pk, RevisionRecord.Status.REVIEW, actor)
        with self.assertRaises(ValidationError):
            transition_revision(revision.pk, RevisionRecord.Status.VALIDATED, actor)
        with self.assertRaises(ValidationError):
            publish_revision(revision.pk, actor)
        material.refresh_from_db()
        revision.refresh_from_db()
        self.assertEqual(material.title, original_title)
        self.assertTrue(material.published)
        self.assertEqual(revision.status, RevisionRecord.Status.DRAFT)


    def test_artifact_pin_requires_exact_calculator_and_commit(self):
        from types import SimpleNamespace
        from apps.calculators.models import CalculatorArtifact
        from apps.calculators.artifacts import resolve_revision_artifact

        material = Calculator.objects.get(legacy_key="qSOFA")
        other = Calculator.objects.exclude(pk=material.pk).first()
        artifact = CalculatorArtifact.objects.create(
            calculator=material, sha256="a" * 64, git_commit="b" * 40, ci_run=1,
        )
        pin = {"sha256": artifact.sha256, "git_commit": artifact.git_commit}
        revision = SimpleNamespace(namespace="calculators", material_id=material.pk,
                                   snapshot={"calculator_artifact": pin})
        self.assertEqual(resolve_revision_artifact(revision), artifact)
        revision.material_id = other.pk
        with self.assertRaises(ValidationError):
            resolve_revision_artifact(revision)
        revision.material_id = material.pk
        pin["git_commit"] = "c" * 40
        with self.assertRaises(ValidationError):
            resolve_revision_artifact(revision)
        pin["git_commit"] = artifact.git_commit
        pin["sha256"] = "invalid"
        with self.assertRaises(ValidationError):
            resolve_revision_artifact(revision)

    def test_verified_bundle_required_again_at_validation(self):
        import hashlib
        import tempfile
        from pathlib import Path
        from django.test import override_settings
        from apps.calculators.models import CalculatorArtifact

        actor = get_user_model().objects.create_superuser(username="bundle-review", password="test")
        material = Calculator.objects.get(legacy_key="qSOFA")
        payload = b"test bundle"
        digest = hashlib.sha256(payload).hexdigest()
        commit = "b" * 40
        CalculatorArtifact.objects.create(calculator=material, sha256=digest, git_commit=commit, ci_run=1)
        revision = create_revision("calculators", material.pk, "patch", actor,
            {"title": material.title, "description": "", "calculator_texts": dict(DEFAULT_TEXTS),
             "calculator_artifact": {"sha256": digest, "git_commit": commit}}, "Test bundle")
        with tempfile.TemporaryDirectory() as root, override_settings(CALCULATOR_ARTIFACT_ROOT=root):
            path = Path(root) / digest / "bundle.js"
            path.parent.mkdir()
            path.write_bytes(payload)
            transition_revision(revision.pk, RevisionRecord.Status.REVIEW, actor)
            path.write_bytes(b"corrupt")
            with self.assertRaises(ValidationError):
                transition_revision(revision.pk, RevisionRecord.Status.VALIDATED, actor)
            revision.refresh_from_db()
            self.assertEqual(revision.status, RevisionRecord.Status.REVIEW)
            path.write_bytes(payload)
            transition_revision(revision.pk, RevisionRecord.Status.VALIDATED, actor)
            revision.refresh_from_db()
            self.assertEqual(revision.status, RevisionRecord.Status.VALIDATED)
            path.write_bytes(b"corrupt")
            with self.assertRaises(ValidationError):
                publish_revision(revision.pk, actor)
            revision.refresh_from_db()
            self.assertEqual(revision.status, RevisionRecord.Status.VALIDATED)
            path.write_bytes(payload)
            publish_revision(revision.pk, actor)
            revision.refresh_from_db()
            self.assertEqual(revision.status, RevisionRecord.Status.PUBLISHED)
