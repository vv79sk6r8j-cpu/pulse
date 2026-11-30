import io
import json
import zipfile
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.test import SimpleTestCase
from .artifact_import import parse_artifact_archive, import_verified_archive


class ArtifactImportTests(SimpleTestCase):
    def archive(self, entries):
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w") as archive:
            for name, value in entries:
                archive.writestr(name, value)
        return stream.getvalue()

    def test_valid_archive(self):
        manifest = {"calculator": "qSOFA"}
        payload = self.archive([("bundle.js", b"test"), ("manifest.json", json.dumps(manifest))])
        self.assertEqual(parse_artifact_archive(payload), (manifest, b"test"))
        with patch("apps.calculators.artifact_import.register_verified_artifact") as register:
            import_verified_archive(payload, verified_run_id=123, verified_commit="a" * 40)
            register.assert_called_once_with(manifest, b"test", verified_run_id=123, verified_commit="a" * 40)

    def test_rejects_unexpected_entries(self):
        for name in ("../bundle.js", "/bundle.js", "nested/bundle.js", "extra.js"):
            with self.subTest(name=name), self.assertRaises(ValidationError):
                parse_artifact_archive(self.archive([(name, b"test"), ("manifest.json", "{}")]))

    def test_rejects_invalid_archive_and_manifest(self):
        for payload in (b"not a zip", self.archive([("bundle.js", b"test"), ("manifest.json", "{")] )):
            with self.assertRaises(ValidationError):
                parse_artifact_archive(payload)

    def test_rejects_oversized_entries(self):
        with patch("apps.calculators.artifact_import.MAX_BUNDLE", 3):
            with self.assertRaises(ValidationError):
                parse_artifact_archive(self.archive([("bundle.js", b"test"), ("manifest.json", "{}")]))

    def test_rejects_symlink(self):
        entry = zipfile.ZipInfo("bundle.js")
        entry.create_system = 3
        entry.external_attr = 0o120777 << 16
        with self.assertRaises(ValidationError):
            parse_artifact_archive(self.archive([(entry, b"target"), ("manifest.json", "{}")]))
