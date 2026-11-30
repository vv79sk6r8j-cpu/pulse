import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory

from django.core.exceptions import ValidationError
from django.test import TestCase, override_settings

from .artifact_registration import register_verified_artifact
from .models import CalculatorArtifact


class ArtifactRegistrationTests(TestCase):
    def setUp(self):
        self.payload = b"standalone test bundle"
        self.digest = hashlib.sha256(self.payload).hexdigest()
        self.commit = "a" * 40
        self.manifest = dict(calculator="qSOFA", sha256=self.digest, git_commit=self.commit, ci_run=123)
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        settings = override_settings(CALCULATOR_ARTIFACT_ROOT=directory.name)
        settings.enable()
        self.addCleanup(settings.disable)

    def register(self, manifest=None, payload=None, run=123, commit=None):
        return register_verified_artifact(
            self.manifest if manifest is None else manifest,
            self.payload if payload is None else payload,
            verified_run_id=run, verified_commit=self.commit if commit is None else commit)

    def test_registration_is_idempotent(self):
        artifact = self.register()
        self.assertEqual(self.register().pk, artifact.pk)
        self.assertEqual((self.root / self.digest / "bundle.js").read_bytes(), self.payload)

    def test_rejects_bad_digest_and_provenance(self):
        for manifest, payload, run in [
            (self.manifest, b"wrong", 123),
            (self.manifest, self.payload, 124),
            ({**self.manifest, "sha256": "../escape"}, self.payload, 123),
        ]:
            with self.assertRaises(ValidationError):
                self.register(manifest, payload, run)
        self.assertFalse(CalculatorArtifact.objects.filter(sha256=self.digest).exists())

    def test_rejects_metadata_replacement(self):
        artifact = self.register()
        with self.assertRaises(ValidationError):
            self.register({**self.manifest, "ci_run": 124}, run=124)
        artifact.refresh_from_db()
        self.assertEqual(artifact.ci_run, 123)

    def test_never_overwrites_corrupt_existing_file(self):
        self.register()
        target = self.root / self.digest / "bundle.js"
        target.write_bytes(b"corrupt")
        with self.assertRaises(ValidationError):
            self.register()
        self.assertEqual(target.read_bytes(), b"corrupt")

    def test_identical_bundle_from_distinct_commits(self):
        first = self.register()
        second = self.register({**self.manifest, "git_commit": "b" * 40, "ci_run": 124},
                               run=124, commit="b" * 40)
        self.assertNotEqual(first.pk, second.pk)
        self.assertEqual(first.sha256, second.sha256)
        self.assertEqual((self.root / self.digest / "bundle.js").read_bytes(), self.payload)
