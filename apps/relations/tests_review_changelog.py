from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied, ValidationError
from .services import create_revision, transition_revision, edit_review_changelog, publish_revision
from apps.calculators.models import Calculator

class ReviewChangelogTests(TestCase):
    def test_audit_and_immutability(self):
        actor = get_user_model().objects.create_superuser(username="changelog",password="test")
        other = get_user_model().objects.create_user(username="ordinary")
        m = Calculator.objects.get(slug="gcs")
        r = create_revision("calculators",m.pk,"patch",actor,{"title":"GCS","description":"Description"},"Before")
        transition_revision(r.pk,"review",actor)
        r.refresh_from_db()
        with self.assertRaises(PermissionDenied):
            edit_review_changelog(r.pk,other,"After","Public",r.updated_at.isoformat())
        old = r.updated_at.isoformat()
        r = edit_review_changelog(r.pk,actor,"After","Public",old)
        self.assertEqual(r.status,"review")
        self.assertIn("Before",r.events.last().comment)
        self.assertIn("After",r.events.last().comment)
        with self.assertRaises(ValidationError):
            edit_review_changelog(r.pk,actor,"Stale","",old)
        r = transition_revision(r.pk,"validated",actor)
        validated = r.validated_at
        r = edit_review_changelog(r.pk,actor,"Final","Public",r.updated_at.isoformat())
        self.assertEqual(r.validated_at,validated)
        self.assertEqual(r.version,"1.0.0")
        self.assertEqual(r.snapshot["title"],"GCS")
        r = publish_revision(r.pk,actor)
        with self.assertRaises(ValidationError):
            edit_review_changelog(r.pk,actor,"Forbidden","",r.updated_at.isoformat())
