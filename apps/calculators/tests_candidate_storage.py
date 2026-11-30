import hashlib
import json
import tempfile
from pathlib import Path
from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase, override_settings
from apps.relations.services import create_revision
from .models import Calculator, CalculatorArtifact
from .candidate_storage import stage_source_candidate
from .candidate_read import read_staged_candidate

class CandidateStorageTests(TestCase):
    def test_quarantine_and_stale_source(self):
        actor = get_user_model().objects.create_superuser(username="candidate-storage", password="test")
        material = Calculator.objects.get(legacy_key="qSOFA")
        source = "export const marker = 42;"
        revision = create_revision("calculators", material.pk, "patch", actor,
            {"title": material.title, "description": "", "calculator_source_draft": source,
             "calculator_artifact": None}, "Candidate")
        payload = b"candidate bundle"
        manifest = {"calculator": "qSOFA", "source_sha256": hashlib.sha256(source.encode()).hexdigest(),
                    "sha256": hashlib.sha256(payload).hexdigest(), "base_commit": "a"*40, "ci_run": 123}
        count = CalculatorArtifact.objects.count()
        with tempfile.TemporaryDirectory() as root, override_settings(CALCULATOR_CANDIDATE_ROOT=root):
            with patch("apps.calculators.candidate_storage.fetch_source_candidate", return_value=(manifest, payload)):
                identity = stage_source_candidate(revision.pk, 123, "a"*40, "token")
                self.assertEqual(stage_source_candidate(revision.pk, 123, "a"*40, "token"), identity)
                directory = Path(root) / identity
                self.assertEqual((directory / "bundle.js").read_bytes(), payload)
                receipt = json.loads((directory / "receipt.json").read_bytes())
                self.assertEqual(receipt["revision_id"], revision.pk)
                self.assertEqual(receipt["version"], revision.version)
                revision.refresh_from_db()
                self.assertIsNone(revision.snapshot["calculator_artifact"])
                self.assertEqual(CalculatorArtifact.objects.count(), count)
                self.assertEqual(read_staged_candidate(revision, identity), (manifest, payload))
                with self.assertRaises(ValidationError):
                    read_staged_candidate(revision, "../bad")
                (directory / "bundle.js").write_bytes(b"corrupt")
                with self.assertRaises(ValidationError):
                    read_staged_candidate(revision, identity)
                (directory / "bundle.js").write_bytes(payload)
                revision.snapshot["calculator_source_draft"] += " "
                revision.save(update_fields=["snapshot"])
                with self.assertRaises(ValidationError):
                    stage_source_candidate(revision.pk, 123, "a"*40, "token")
                self.assertEqual(len(list(Path(root).iterdir())), 1)
                with self.assertRaises(ValidationError):
                    read_staged_candidate(revision, identity)

    @override_settings(CALCULATOR_TRUSTED_BUILD_COMMITS=("b"*40,))
    def test_registration_preserves_source(self):
        from .candidate_registration import register_staged_candidate, attach_staged_candidate
        from .editor import DEFAULT_TEXTS
        from django.core.exceptions import PermissionDenied
        actor = get_user_model().objects.create_superuser(username="candidate-register", password="test")
        material = Calculator.objects.get(legacy_key="qSOFA")
        source = "export const marker = 42;"
        revision = create_revision("calculators", material.pk, "patch", actor,
            {"title": material.title, "description": "", "calculator_source_draft": source,
             "calculator_artifact": None}, "Candidate")
        revision.snapshot["calculator_texts"] = DEFAULT_TEXTS.copy()
        revision.save(update_fields=["snapshot"])
        payload = b"registered candidate"
        manifest = {"calculator": "qSOFA", "source_sha256": hashlib.sha256(source.encode()).hexdigest(),
                    "sha256": hashlib.sha256(payload).hexdigest(), "base_commit": "b"*40, "ci_run": 124}
        with tempfile.TemporaryDirectory() as root, override_settings(
                CALCULATOR_CANDIDATE_ROOT=str(Path(root)/"candidates"),
                CALCULATOR_ARTIFACT_ROOT=str(Path(root)/"artifacts")):
            with patch("apps.calculators.candidate_storage.fetch_source_candidate", return_value=(manifest, payload)):
                identity = stage_source_candidate(revision.pk, 124, "b"*40, "token")
            with override_settings(CALCULATOR_TRUSTED_BUILD_COMMITS=()):
                with self.assertRaises(ValidationError):
                    register_staged_candidate(revision.pk, identity)
            artifact = register_staged_candidate(revision.pk, identity)
            self.assertEqual(artifact.source_text, source)
            self.assertEqual(artifact.source_sha256, manifest["source_sha256"])
            self.assertEqual(register_staged_candidate(revision.pk, identity).pk, artifact.pk)
            revision.refresh_from_db()
            self.assertIsNone(revision.snapshot["calculator_artifact"])

            outsider = get_user_model().objects.create_user(username="candidate-outsider")
            with self.assertRaises(PermissionDenied):
                attach_staged_candidate(revision.pk, identity, outsider)
            attached = attach_staged_candidate(revision.pk, identity, actor)
            self.assertEqual(attached.status, "draft")
            self.assertNotIn("calculator_source_draft", attached.snapshot)
            self.assertEqual(attached.snapshot["calculator_artifact"],
                {"sha256": artifact.sha256, "git_commit": artifact.git_commit})

            from apps.relations.services import transition_revision, publish_revision
            from .artifact_storage import read_verified_bundle
            with self.assertRaises(ValidationError):
                publish_revision(attached.pk, actor)
            transition_revision(attached.pk, "review", actor)
            transition_revision(attached.pk, "validated", actor)
            publish_revision(attached.pk, actor)
            attached.refresh_from_db()
            self.assertEqual(attached.status, "published")
            self.assertEqual(attached.snapshot["calculator_texts"], DEFAULT_TEXTS)
            self.assertEqual(attached.snapshot["calculator_artifact"]["sha256"], manifest["sha256"])
            self.assertEqual(read_verified_bundle(attached), payload)
