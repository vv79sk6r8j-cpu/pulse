from django.contrib.auth import get_user_model
from django.test import TestCase
from apps.relations.services import create_revision
from .models import Calculator, CandidateBuildRequest
from .source_build_request import source_build_request

class CandidateBuildRequestTests(TestCase):
    def test_persistence_and_replacement(self):
        actor = get_user_model().objects.create_superuser(username="build-request", password="test")
        material = Calculator.objects.get(legacy_key="qSOFA")
        revision = create_revision("calculators", material.pk, "patch", actor,
            {"title": material.title, "description": "", "calculator_source_draft": "export const marker = 1;",
             "calculator_artifact": None}, "Candidate")
        digest = source_build_request(revision)["source_sha256"]
        first = CandidateBuildRequest.objects.create(revision=revision, request_id="a"*32,
            source_sha256=digest, candidate_identity="b"*64)
        self.assertEqual(CandidateBuildRequest.objects.get(revision_id=revision.pk).candidate_identity, "b"*64)
        revision.snapshot["calculator_source_draft"] += " "
        revision.save(update_fields=["snapshot"])
        new_digest = source_build_request(revision)["source_sha256"]
        self.assertNotEqual(first.source_sha256, new_digest)
        CandidateBuildRequest.objects.update_or_create(revision=revision,
            defaults={"request_id": "c"*32, "source_sha256": new_digest, "candidate_identity": ""})
        self.assertFalse(CandidateBuildRequest.objects.filter(pk=first.pk, request_id="a"*32).update(candidate_identity="d"*64))
        first.refresh_from_db()
        self.assertEqual(first.candidate_identity, "")
        self.assertEqual(first.source_sha256, new_digest)

    def test_all_versioned_tools_source_requests(self):
        from .scale_registry import SOURCE_PATHS
        from django.core.exceptions import ValidationError
        actor = get_user_model().objects.create_superuser(username="all-build-requests", password="test")
        for key, path in SOURCE_PATHS.items():
            with self.subTest(calculator=key):
                material = Calculator.objects.get(legacy_key=key)
                revision = create_revision("calculators", material.pk, "patch", actor,
                    {"title": material.title, "description": "", "calculator_source_draft": "export const marker = 1;",
                     "calculator_artifact": None}, "Candidate")
                request = source_build_request(revision)
                self.assertEqual(request["calculator"], key)
                self.assertEqual(request["path"], path)
                self.assertEqual(request["revision_id"], revision.pk)
                revision.snapshot["calculator_artifact"] = {"sha256": "a"*64, "git_commit": "b"*40}
                with self.assertRaises(ValidationError):
                    source_build_request(revision)
