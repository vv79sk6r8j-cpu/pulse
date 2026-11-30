import base64
import hashlib
import tempfile
from pathlib import Path

from django.test import TestCase, override_settings
from django.urls import reverse

from apps.calculators.editor import DEFAULT_TEXTS
from apps.calculators.models import Calculator, CalculatorArtifact
from apps.relations.editorial import RevisionRecord


class PublicCalculatorRevisionTests(TestCase):
    def test_exact_published_revision_and_corrupt_bundle(self):
        material = Calculator.objects.get(legacy_key="qSOFA")
        payload = b"console.log('published bundle');"
        digest = hashlib.sha256(payload).hexdigest()
        artifact = CalculatorArtifact.objects.create(
            calculator=material, sha256=digest, git_commit="a" * 40, ci_run=1)
        snapshot = {"title": material.title, "description": "",
                    "calculator_texts": {**DEFAULT_TEXTS, "respLabel": "Published marker"},
                    "calculator_artifact": {"sha256": digest, "git_commit": artifact.git_commit}}
        # Fixture only: publication service remains intentionally locked.
        RevisionRecord.objects.filter(namespace="calculators", material_id=material.pk,
                                      status="published").update(status="archived")
        RevisionRecord.objects.create(namespace="calculators", material_id=material.pk,
            version="90.0.0", status="published", snapshot=snapshot, changelog_internal="Fixture")
        RevisionRecord.objects.create(namespace="calculators", material_id=material.pk,
            version="90.0.1", status="draft",
            snapshot={**snapshot, "calculator_texts": {**DEFAULT_TEXTS, "respLabel": "Draft marker"}},
            changelog_internal="Draft fixture")
        url = reverse("material-calculators", kwargs={"slug": material.slug})
        with tempfile.TemporaryDirectory() as root, override_settings(CALCULATOR_ARTIFACT_ROOT=root):
            path = Path(root) / digest / "bundle.js"
            path.parent.mkdir()
            path.write_bytes(payload)
            response = self.client.get(url)
            self.assertContains(response, "Published marker")
            self.assertContains(response, base64.b64encode(payload).decode("ascii"))
            self.assertContains(response, "90.0.0")
            self.assertNotContains(response, "Draft marker")
            self.assertTemplateUsed(response, "public/calculator_revision.html")
            path.write_bytes(b"corrupt")
            response = self.client.get(url)
            self.assertContains(response, "Калькулятор временно недоступен", status_code=503)
            self.assertNotContains(response, "<iframe", status_code=503)
            path.unlink()
            self.assertEqual(self.client.get(url).status_code, 503)
