import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from django.core.exceptions import ValidationError
from django.test import TestCase, override_settings
from .models import Calculator, CalculatorArtifact
from .artifact_storage import read_verified_bundle


class ArtifactStorageTests(TestCase):
    def test_bundle_integrity(self):
        material = Calculator.objects.get(legacy_key="qSOFA")
        payload = b"console.log('test');"
        digest = hashlib.sha256(payload).hexdigest()
        commit = "b" * 40
        CalculatorArtifact.objects.create(calculator=material, sha256=digest,
                                          git_commit=commit, ci_run=1)
        revision = SimpleNamespace(namespace="calculators", material_id=material.pk,
            snapshot={"calculator_artifact": {"sha256": digest, "git_commit": commit}})
        with override_settings(CALCULATOR_ARTIFACT_ROOT=None):
            with self.assertRaises(ValidationError):
                read_verified_bundle(revision)
        with TemporaryDirectory() as root, override_settings(CALCULATOR_ARTIFACT_ROOT=root):
            with self.assertRaises(ValidationError):
                read_verified_bundle(revision)
            path = Path(root) / digest / "bundle.js"
            path.parent.mkdir()
            path.write_bytes(b"corrupt")
            with self.assertRaises(ValidationError):
                read_verified_bundle(revision)
            path.write_bytes(payload)
            self.assertEqual(read_verified_bundle(revision), payload)
