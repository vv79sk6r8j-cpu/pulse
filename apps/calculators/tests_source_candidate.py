import hashlib
from types import SimpleNamespace
from unittest.mock import patch
from django.core.exceptions import ValidationError
from django.test import SimpleTestCase
from .source_candidate import validate_source_candidate

class SourceCandidateTests(SimpleTestCase):
    def test_candidate_identity(self):
        revision = SimpleNamespace()
        payload = b"candidate bundle"
        source_digest = hashlib.sha256(b"source").hexdigest()
        manifest = {"calculator": "qSOFA", "source_sha256": source_digest,
                    "sha256": hashlib.sha256(payload).hexdigest(),
                    "base_commit": "a" * 40, "ci_run": 123}
        with patch("apps.calculators.source_candidate.source_build_request",
                   return_value={"calculator": "qSOFA", "source_sha256": source_digest}) as request:
            def validate(candidate=manifest, data=payload):
                return validate_source_candidate(revision, candidate, data,
                    verified_run_id=123, verified_base_commit="a" * 40)
            self.assertEqual(validate(), manifest)
            for key, value in [("calculator", "SOFA"), ("source_sha256", "b" * 64),
                               ("sha256", "c" * 64), ("base_commit", "d" * 40),
                               ("ci_run", 124), ("ci_run", True)]:
                with self.subTest(key=key, value=value), self.assertRaises(ValidationError):
                    validate({**manifest, key: value})
            with self.assertRaises(ValidationError):
                validate(data=b"corrupted")
            with self.assertRaises(ValidationError):
                validate({**manifest, "extra": True})
            request.return_value["source_sha256"] = hashlib.sha256(b"edited source").hexdigest()
            with self.assertRaises(ValidationError):
                validate()
