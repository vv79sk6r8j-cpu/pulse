from copy import deepcopy
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from apps.pocus.models import Protocol
from apps.pocus.schema import WINDOW_FIELDS, validate_protocol
from apps.relations.services import create_revision, transition_revision, publish_revision


def sample_protocol():
    window = {field: "Тест" for field in WINDOW_FIELDS}
    window.update(id="cardiac", media=[])
    return {"schema_version": 1, "windows": [window], "study": {}, "act": {}, "sources": []}


class PocusEditorialTests(TestCase):
    def setUp(self):
        self.actor = get_user_model().objects.create_superuser(
            username="pocus-editor", email="pocus@example.invalid", password="test-password")
        self.material = Protocol.objects.create(slug="test-efast", title="Тест")

    def revision(self, protocol):
        return create_revision("pocus", self.material.pk, "patch", self.actor,
                               {"title": "Тест", "description": "", "protocol": protocol}, "Тест")

    def test_schema_rejects_duplicate_window_ids(self):
        protocol = sample_protocol()
        protocol["windows"].append(deepcopy(protocol["windows"][0]))
        with self.assertRaises(ValidationError):
            validate_protocol(protocol)

    def test_invalid_revision_cannot_enter_review(self):
        revision = self.revision({})
        with self.assertRaises(ValidationError):
            transition_revision(revision.pk, "review", self.actor)
        revision.refresh_from_db()
        self.assertEqual(revision.status, "draft")

    def test_valid_structure_can_be_reviewed_but_not_published_yet(self):
        revision = self.revision(sample_protocol())
        transition_revision(revision.pk, "review", self.actor)
        transition_revision(revision.pk, "validated", self.actor)
        with self.assertRaises(ValidationError):
            publish_revision(revision.pk, self.actor)
        revision.refresh_from_db()
        self.material.refresh_from_db()
        self.assertEqual(revision.status, "validated")
        self.assertFalse(self.material.published)
