from unittest.mock import patch
from django.test import SimpleTestCase
from django.core.exceptions import ValidationError
from .candidate_status import candidate_status, import_completed_candidate
from .github_provenance import REPOSITORY, BRANCH

class CandidateStatusTests(SimpleTestCase):
    @patch("apps.calculators.candidate_status._get")
    @patch("apps.calculators.candidate_storage.stage_source_candidate")
    def test_import_only_successful_candidate(self, stage, get):
        run = {"id": 123, "head_branch": BRANCH, "event": "workflow_dispatch",
               "path": ".github/workflows/qsofa-source-build.yml",
               "head_repository": {"full_name": REPOSITORY},
               "repository": {"full_name": REPOSITORY}, "run_attempt": 1,
               "head_sha": "a"*40, "status": "in_progress", "conclusion": None}
        get.return_value = run
        self.assertEqual(candidate_status(123, "token")["status"], "in_progress")
        with self.assertRaises(ValidationError):
            import_completed_candidate(42, 123, "token")
        stage.assert_not_called()
        run.update(status="completed", conclusion="success")
        stage.return_value = "receipt"
        self.assertEqual(import_completed_candidate(42, 123, "token"), "receipt")
        stage.assert_called_once_with(42, 123, "a"*40, "token")
        run["event"] = "push"
        with self.assertRaises(ValidationError):
            candidate_status(123, "token")


    @patch("apps.calculators.candidate_status.candidate_status")
    @patch("apps.calculators.candidate_status._get")
    def test_find_exact_request(self, get, status):
        from .candidate_status import find_candidate_run
        key = "a"*32
        get.return_value = {"workflow_runs": [{"id": 123, "display_title": "qSOFA " + key},
                                              {"id": 456, "display_title": "qSOFA " + "b"*32}]}
        status.return_value = {"run_id": 123}
        self.assertEqual(find_candidate_run(key, "token"), {"run_id": 123})
        status.assert_called_once_with(123, "token")
        get.return_value["workflow_runs"].append({"id": 789, "display_title": "qSOFA " + key})
        with self.assertRaises(ValidationError):
            find_candidate_run(key, "token")
