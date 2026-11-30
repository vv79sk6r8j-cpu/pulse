import io
import json
import zipfile
from unittest.mock import patch
from django.core.exceptions import ValidationError
from django.test import SimpleTestCase
from .candidate_import import parse_candidate_archive, fetch_source_candidate

def archive(entries):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as z:
        for name, value in entries:
            z.writestr(name, value)
    return stream.getvalue()

class CandidateImportTests(SimpleTestCase):
    def test_archive(self):
        entries = [("candidate.json", json.dumps({"test": True})), ("bundle.js", b"bundle")]
        self.assertEqual(parse_candidate_archive(archive(entries)), ({"test": True}, b"bundle"))
        for bad in [b"invalid", archive(entries + [("../extra", b"x")]),
                    archive(entries[:1]), archive([("candidate.json", "x" * 4097), entries[1]])]:
            with self.assertRaises(ValidationError):
                parse_candidate_archive(bad)

    @patch("apps.calculators.candidate_import.validate_source_candidate")
    @patch("apps.calculators.candidate_import.download_artifact")
    @patch("apps.calculators.candidate_import.verify_candidate_run")
    def test_fetch(self, verify, download, validate):
        verify.return_value = 456
        download.return_value = archive([("candidate.json", "{}"), ("bundle.js", b"bundle")])
        validate.return_value = {"verified": True}
        revision = object()
        self.assertEqual(fetch_source_candidate(revision, 123, "a" * 40, "token"),
                         ({"verified": True}, b"bundle"))
        verify.assert_called_once_with(123, "a" * 40, "token")
        download.assert_called_once_with(456, "token")
        validate.assert_called_once_with(revision, {}, b"bundle",
            verified_run_id=123, verified_base_commit="a" * 40)
        verify.side_effect = ValidationError("Rejected")
        download.reset_mock()
        with self.assertRaises(ValidationError):
            fetch_source_candidate(revision, 123, "a" * 40, "token")
        download.assert_not_called()
