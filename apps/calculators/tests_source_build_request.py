import hashlib
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from apps.calculators.models import Calculator
from apps.calculators.source_build_request import source_build_request
from apps.relations.services import create_revision

class SourceBuildRequestTests(TestCase):
    def test_request_identity_and_rejections(self):
        actor = get_user_model().objects.create_superuser(username="build-request", password="test")
        material = Calculator.objects.get(legacy_key="qSOFA")
        source = "export const marker = 42; // тест"
        revision = create_revision("calculators", material.pk, "patch", actor,
            {"title": material.title, "description": "", "calculator_source_draft": source,
             "calculator_artifact": None}, "Build request")
        request = source_build_request(revision)
        self.assertEqual(request["revision_id"], revision.pk)
        self.assertEqual(request["version"], revision.version)
        self.assertEqual(request["path"], "src/scales/qsofa.ts")
        self.assertEqual(request["source"], source)
        self.assertEqual(request["source_sha256"], hashlib.sha256(source.encode("utf-8")).hexdigest())
        revision.snapshot["calculator_source_draft"] += " "
        self.assertNotEqual(source_build_request(revision)["source_sha256"], request["source_sha256"])
        revision.snapshot["calculator_artifact"] = {"sha256": "a" * 64}
        with self.assertRaises(ValidationError):
            source_build_request(revision)
        revision.snapshot["calculator_artifact"] = None
        revision.status = "validated"
        with self.assertRaises(ValidationError):
            source_build_request(revision)
        revision.status = "draft"
        revision.snapshot["calculator_source_draft"] = "x" * 100001
        with self.assertRaises(ValidationError):
            source_build_request(revision)
