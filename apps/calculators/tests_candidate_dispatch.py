import base64
import hashlib
import json
from unittest.mock import patch, Mock
from django.test import SimpleTestCase
from django.core.exceptions import ValidationError
from .candidate_dispatch import dispatch_candidate

class CandidateDispatchTests(SimpleTestCase):
    @patch("apps.calculators.candidate_dispatch.build_opener")
    @patch("apps.calculators.candidate_dispatch.source_build_request")
    def test_dispatch(self, source_request, opener):
        source = "export const marker = 42;"
        digest = hashlib.sha256(source.encode()).hexdigest()
        source_request.return_value = {"source": source, "source_sha256": digest, "calculator": "qSOFA"}
        response = opener.return_value.open.return_value.__enter__.return_value
        response.status = 204
        self.assertEqual(dispatch_candidate(Mock(), "test-token"), digest)
        request = opener.return_value.open.call_args.args[0]
        body = json.loads(request.data)
        self.assertEqual(body["ref"], "feature/v0.5-django")
        self.assertEqual(base64.b64decode(body["inputs"]["source_base64"]).decode(), source)
        self.assertEqual(body["inputs"]["source_sha256"], digest)
        self.assertIn("/qsofa-source-build.yml/", request.full_url)
        self.assertNotIn("calculator", body["inputs"])
        for key in ("RASS", "GCS", "FOUR", "ASA", "SOFA", "KDIGO", "IBW", "Renal", "Infusion"):
            with self.subTest(calculator=key):
                source_request.return_value["calculator"] = key
                self.assertEqual(dispatch_candidate(Mock(), "test-token"), digest)
                request = opener.return_value.open.call_args.args[0]
                self.assertIn("/scale-source-build.yml/", request.full_url)
                self.assertEqual(json.loads(request.data)["inputs"]["calculator"], key)
        response.status = 200
        with self.assertRaises(ValidationError):
            dispatch_candidate(Mock(), "test-token")
        with self.assertRaises(ValidationError):
            dispatch_candidate(Mock(), "")
        opener.return_value.open.side_effect = OSError("network")
        with self.assertRaises(ValidationError):
            dispatch_candidate(Mock(), "test-token")
