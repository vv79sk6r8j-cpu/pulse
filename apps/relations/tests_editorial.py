from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError, PermissionDenied
from .editorial import RevisionRecord
from .services import transition_revision
class EditorialTests(TestCase):
    def setUp(self):
        self.actor = get_user_model().objects.create_superuser(username="reviewer", password="test-only")
        self.r = RevisionRecord.objects.create(namespace="calculators", material_id=1, version="1.0", author=self.actor)
    def test_review(self):
        transition_revision(self.r.pk, "review", self.actor)
        result = transition_revision(self.r.pk, "validated", self.actor)
        self.assertEqual(result.reviewer, self.actor)
        self.assertIsNotNone(result.validated_at)
    def test_no_skip(self):
        with self.assertRaises(ValidationError):
            transition_revision(self.r.pk, "validated", self.actor)
    def test_no_permission(self):
        actor = get_user_model().objects.create_user(username="ordinary")
        with self.assertRaises(PermissionDenied):
            transition_revision(self.r.pk, "review", actor)
