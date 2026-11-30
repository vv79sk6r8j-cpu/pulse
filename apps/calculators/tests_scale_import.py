from unittest.mock import patch
from django.test import SimpleTestCase
from django.core.exceptions import ValidationError
from .scale_import import import_scale
from .github_provenance import REPOSITORY, BRANCH

class ScaleImportTests(SimpleTestCase):
    def test_import_identity(self):
        commit = "a" * 40
        run = dict(id=1, head_sha=commit, head_branch=BRANCH, event="push", path=".github/workflows/scale-revision-builds.yml", status="completed", conclusion="success", run_attempt=1, repository={"full_name":REPOSITORY}, head_repository={"full_name":REPOSITORY})
        jobs = {"total_count":1,"jobs":[{"name":"scales","status":"completed","conclusion":"success"}]}
        artifacts = {"total_count":1,"artifacts":[{"name":"scale-gcs-"+commit,"expired":False,"id":2}]}
        with patch("apps.calculators.scale_import._get", side_effect=[run,jobs,artifacts]), patch("apps.calculators.scale_import.download_artifact",return_value=b"zip"), patch("apps.calculators.scale_import.parse_artifact_archive",return_value=({"calculator":"GCS"},b"bundle")), patch("apps.calculators.scale_import.register_verified_artifact") as register:
            import_scale("GCS",1,commit,"token")
            register.assert_called_once_with({"calculator":"GCS"},b"bundle",verified_run_id=1,verified_commit=commit)
        with patch("apps.calculators.scale_import._get", side_effect=[run,jobs,artifacts]), patch("apps.calculators.scale_import.download_artifact",return_value=b"zip"), patch("apps.calculators.scale_import.parse_artifact_archive",return_value=({"calculator":"ASA"},b"bundle")):
            with self.assertRaises(ValidationError):
                import_scale("GCS",1,commit,"token")
