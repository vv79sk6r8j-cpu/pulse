from unittest.mock import patch
from django.core.exceptions import ValidationError
from django.test import SimpleTestCase, override_settings
from .candidate_provenance import verify_candidate_run
from .github_provenance import REPOSITORY, BRANCH

class CandidateProvenanceTests(SimpleTestCase):
    @override_settings(CALCULATOR_TRUSTED_BUILD_COMMITS=("a"*40,))
    def test_provenance(self):
        run = dict(id=123, head_sha="a"*40, head_branch=BRANCH, event="workflow_dispatch",
            path=".github/workflows/qsofa-source-build.yml", status="completed",
            conclusion="success", run_attempt=1, head_repository={"full_name": REPOSITORY},
            repository={"full_name": REPOSITORY})
        jobs = {"total_count": 1, "jobs": [{"name": "build", "status": "completed", "conclusion": "success"}]}
        artifacts = {"total_count": 1, "artifacts": [{"id": 456, "name": "qsofa-source-candidate", "expired": False}]}
        with patch("apps.calculators.candidate_provenance._get", side_effect=[run, jobs, artifacts]):
            self.assertEqual(verify_candidate_run(123, "a"*40, "token"), 456)
        for key, value in [("event", "push"), ("run_attempt", 2), ("conclusion", "failure"), ("head_branch", "main")]:
            with patch("apps.calculators.candidate_provenance._get", return_value={**run, key: value}):
                with self.assertRaises(ValidationError):
                    verify_candidate_run(123, "a"*40, "token")
        with patch("apps.calculators.candidate_provenance._get", side_effect=[run, jobs, {"total_count": 0, "artifacts": []}]):
            with self.assertRaises(ValidationError):
                verify_candidate_run(123, "a"*40, "token")


    @override_settings(CALCULATOR_TRUSTED_BUILD_COMMITS=())
    @patch("apps.calculators.candidate_provenance._get")
    def test_untrusted_commit(self, get):
        with self.assertRaises(ValidationError):
            verify_candidate_run(123, "a"*40, "token")
        get.assert_not_called()

    @override_settings(CALCULATOR_TRUSTED_BUILD_COMMITS=("a"*40,))
    def test_scale_matrix_provenance(self):
        from .scale_registry import SCALE_KEYS
        run = dict(id=123, head_sha="a"*40, head_branch=BRANCH, event="workflow_dispatch",
            path=".github/workflows/scale-source-build.yml", status="completed",
            conclusion="success", run_attempt=1, head_repository={"full_name": REPOSITORY},
            repository={"full_name": REPOSITORY})
        artifacts = {"total_count": 1, "artifacts": [{"id": 456, "name": "scale-source-candidate", "expired": False}]}
        for key in SCALE_KEYS:
            with self.subTest(calculator=key):
                jobs = {"total_count": 1, "jobs": [{"name": f"build ({key})", "status": "completed", "conclusion": "success"}]}
                with patch("apps.calculators.candidate_provenance._get", side_effect=[run, jobs, artifacts]):
                    self.assertEqual(verify_candidate_run(123, "a"*40, "token"), 456)
                with patch("apps.calculators.candidate_provenance._get", side_effect=[{**run, "event": "push"}, jobs, artifacts]):
                    with self.assertRaises(ValidationError):
                        verify_candidate_run(123, "a"*40, "token")
