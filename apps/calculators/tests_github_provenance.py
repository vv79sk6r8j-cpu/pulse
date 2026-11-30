from copy import deepcopy
from unittest.mock import patch
from django.core.exceptions import ValidationError
from django.test import SimpleTestCase
from .github_provenance import verify_ci_run, REPOSITORY, BRANCH, WORKFLOW, REQUIRED_JOBS


class GithubProvenanceTests(SimpleTestCase):
    def setUp(self):
        self.commit = "a" * 40
        self.run = dict(id=123, head_sha=self.commit, head_branch=BRANCH,
                        event="push", path=WORKFLOW, status="completed",
                        conclusion="success", run_attempt=1,
                        head_repository={"full_name": REPOSITORY},
                        repository={"full_name": REPOSITORY})
        self.jobs = dict(total_count=len(REQUIRED_JOBS), jobs=[
            dict(name=name, status="completed", conclusion="success")
            for name in REQUIRED_JOBS])
        self.artifacts = dict(total_count=1, artifacts=[
            dict(id=456, name="qsofa-bundle-" + self.commit, expired=False)])

    def verify(self, run=None, jobs=None, artifacts=None):
        with patch("apps.calculators.github_provenance._get", side_effect=[
            self.run if run is None else run,
            self.jobs if jobs is None else jobs,
            self.artifacts if artifacts is None else artifacts]):
            return verify_ci_run(123, self.commit, "test-token")

    def test_valid_run(self):
        self.assertEqual(self.verify(), 456)

    def test_untrusted_run(self):
        for key, value in [
            ("head_sha", "b" * 40), ("head_branch", "main"),
            ("event", "pull_request"), ("path", "other.yml"),
            ("conclusion", "failure"), ("status", "in_progress"),
            ("head_repository", {"full_name": "other/repo"}),
            ("repository", {"full_name": "other/repo"}),
        ]:
            with self.subTest(key=key), self.assertRaises(ValidationError):
                self.verify(run={**self.run, key: value})

    def test_failed_or_missing_job(self):
        jobs = deepcopy(self.jobs)
        jobs["jobs"][0]["conclusion"] = "failure"
        with self.assertRaises(ValidationError):
            self.verify(jobs=jobs)
        jobs["jobs"].pop(0)
        with self.assertRaises(ValidationError):
            self.verify(jobs=jobs)

    def test_expired_or_ambiguous_artifact(self):
        artifacts = deepcopy(self.artifacts)
        artifacts["artifacts"][0]["expired"] = True
        with self.assertRaises(ValidationError):
            self.verify(artifacts=artifacts)
        artifacts = deepcopy(self.artifacts)
        artifacts["artifacts"].append({**artifacts["artifacts"][0], "id": 789})
        artifacts["total_count"] = 2
        with self.assertRaises(ValidationError):
            self.verify(artifacts=artifacts)
