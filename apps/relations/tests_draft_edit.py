from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from apps.calculators.models import Calculator
from .editorial import RevisionRecord

class DraftEditTests(TestCase):
    def test_create_edit_submit(self):
        actor = get_user_model().objects.create_superuser(username="draftadmin",password="test")
        self.client.force_login(actor)
        m = Calculator.objects.get(slug="gcs")
        original = m.title
        data = {"title":"New title","description":"Draft","changelog_internal":"Update","kind":"patch"}
        url = reverse("pulse_draft_create",args=["calculators",m.pk])
        self.assertEqual(self.client.post(url,data).status_code,302)
        r = RevisionRecord.objects.get(namespace="calculators",material_id=m.pk)
        edit = reverse("pulse_draft_edit",args=[r.pk])
        data.update(title="Revised title",action="review")
        self.assertEqual(self.client.post(edit,data).status_code,200)
        r.refresh_from_db()
        self.assertEqual(r.status,"draft")
        import hashlib
        from tempfile import TemporaryDirectory
        from django.test import override_settings
        from apps.calculators.artifact_registration import register_verified_artifact
        payload = b"export const test = 1;"
        with TemporaryDirectory() as root, override_settings(CALCULATOR_ARTIFACT_ROOT=root):
            artifact = register_verified_artifact({"calculator":"GCS","sha256":hashlib.sha256(payload).hexdigest(),"git_commit":"a"*40,"ci_run":1},payload,verified_run_id=1,verified_commit="a"*40)
            data["artifact"] = artifact.pk
            self.assertEqual(self.client.post(edit,data).status_code,302)
        r.refresh_from_db()
        m.refresh_from_db()
        self.assertEqual(r.status,"review")
        self.assertEqual(r.snapshot["title"],"Revised title")
        self.assertEqual(m.title,original)
        self.assertEqual(self.client.post(edit,data).status_code,403)
