from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from apps.calculators.models import Calculator
from apps.calculators.editor import DEFAULT_TEXTS
from apps.relations.editorial import RevisionRecord
from apps.relations.services import create_revision, transition_revision, publish_revision


class CalculatorRevisionGuardTests(TestCase):
    def test_text_revision_without_artifact_cannot_replace_live_material(self):
        actor = get_user_model().objects.create_superuser(
            username="calculator-guard", password="test"
        )
        material = Calculator.objects.get(legacy_key="qSOFA")
        original_title = material.title
        self.assertTrue(material.published)
        revision = create_revision(
            "calculators", material.pk, "patch", actor,
            {"title": "Candidate", "description": "",
             "calculator_texts": dict(DEFAULT_TEXTS)},
            "Text revision without a verified artifact",
        )
        transition_revision(revision.pk, RevisionRecord.Status.REVIEW, actor)
        transition_revision(revision.pk, RevisionRecord.Status.VALIDATED, actor)
        with self.assertRaises(ValidationError):
            publish_revision(revision.pk, actor)
        material.refresh_from_db()
        revision.refresh_from_db()
        self.assertEqual(material.title, original_title)
        self.assertTrue(material.published)
        self.assertEqual(revision.status, RevisionRecord.Status.VALIDATED)
