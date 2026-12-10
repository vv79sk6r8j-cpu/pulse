import hashlib
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.core.management import call_command, CommandError
from django.test import TestCase, override_settings

from apps.calculators.models import Calculator, CalculatorArtifact
from apps.relations.editorial import RevisionRecord


class ImportedDraftTests(TestCase):
    def setUp(self):
        self.actor = get_user_model().objects.create_superuser(username="importer", password="test")
        self.material = Calculator.objects.get(legacy_key="qSOFA")
        self.original_publication = self.material.published
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        settings = override_settings(CALCULATOR_ARTIFACT_ROOT=directory.name)
        settings.enable()
        self.addCleanup(settings.disable)
        payload = b"test bundle"
        digest = hashlib.sha256(payload).hexdigest()
        self.bundle = Path(directory.name) / digest / "bundle.js"
        self.bundle.parent.mkdir()
        self.bundle.write_bytes(payload)
        self.artifact = CalculatorArtifact.objects.create(
            calculator=self.material, sha256=digest, git_commit="a"*40, ci_run=123)

    def run_import(self, apply=False, actor="importer"):
        call_command("create_imported_drafts", 123, "a"*40,
                     actor=actor, apply=apply, stdout=StringIO())

    def test_preview_apply_and_repeat(self):
        self.run_import()
        self.assertFalse(RevisionRecord.objects.exists())
        self.run_import(apply=True)
        revision = RevisionRecord.objects.get()
        self.assertEqual(revision.status, RevisionRecord.Status.DRAFT)
        self.assertEqual(revision.version, "1.0.0")
        self.assertEqual(revision.author, self.actor)
        self.assertEqual(revision.snapshot["calculator_artifact"]["sha256"], self.artifact.sha256)
        self.assertIsNone(revision.validated_at)
        self.assertIsNone(revision.published_at)
        self.assertEqual(revision.events.count(), 1)
        self.material.refresh_from_db()
        self.assertEqual(self.material.published, self.original_publication)
        self.run_import(apply=True)
        self.assertEqual(RevisionRecord.objects.count(), 1)

    def test_corrupt_bundle_rejected(self):
        self.bundle.write_bytes(b"corrupt")
        with self.assertRaises(CommandError):
            self.run_import(apply=True)
        self.assertFalse(RevisionRecord.objects.exists())

    def test_unauthorized_actor_rejected(self):
        get_user_model().objects.create_user(username="outsider")
        with self.assertRaises(CommandError):
            self.run_import(apply=True, actor="outsider")
        self.assertFalse(RevisionRecord.objects.exists())

    def test_qsofa_editor_exposes_entire_shared_dictionary(self):
        from apps.calculators.editor import QsofaDraftForm
        from apps.calculators.scale_texts import SCALE_TEXTS
        defaults = SCALE_TEXTS["qSOFA"]
        form = QsofaDraftForm(material_id=self.material.pk, initial={
            "calculator_texts": {"respLabel": "Сохранённая подпись"}
        })
        self.assertEqual(
            {name[5:] for name in form.fields if name.startswith("text_")},
            set(defaults),
        )
        self.assertEqual(form.fields["text_respLabel"].initial, "Сохранённая подпись")
        self.assertEqual(form.fields["text_disclaimer"].initial, defaults["disclaimer"])
