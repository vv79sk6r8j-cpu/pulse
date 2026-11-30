from django.test import TestCase
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.exceptions import ValidationError, PermissionDenied
from apps.calculators.models import Calculator
from .services import create_revision, transition_revision, publish_revision
from .editorial import RevisionEvent

class ReturnValidatedTests(TestCase):
    def test_editor_returns_validated_revision(self):
        admin = get_user_model().objects.create_superuser(username="adminreturn",password="test")
        editor = get_user_model().objects.create_user(username="editorreturn")
        editor.user_permissions.add(Permission.objects.get(content_type__app_label="relations",codename="change_revisionrecord"))
        material = Calculator.objects.get(slug="gcs")
        r = create_revision("calculators",material.pk,"patch",admin,{"title":"GCS","description":""},"Update")
        transition_revision(r.pk,"review",admin)
        transition_revision(r.pk,"validated",admin,"Approved")
        with self.assertRaises(ValidationError):
            transition_revision(r.pk,"changes",editor)
        returned = transition_revision(r.pk,"changes",editor,"Correction required")
        self.assertEqual(returned.version,r.version)
        self.assertIsNone(returned.reviewer_id)
        self.assertIsNone(returned.validated_at)
        self.assertEqual(returned.review_notes,"")
        self.assertTrue(RevisionEvent.objects.filter(revision=r, new_status="validated",actor=admin,comment="Approved").exists())
        self.assertTrue(RevisionEvent.objects.filter(revision=r, new_status="changes",actor=editor,comment="Correction required").exists())
        with self.assertRaises(ValidationError):
            publish_revision(r.pk,admin)
        self.assertEqual(self.client.get("/calculators/gcs/").status_code,200)
        transition_revision(r.pk,"review",editor)
        with self.assertRaises(PermissionDenied):
            transition_revision(r.pk,"validated",editor)
        transition_revision(r.pk,"validated",admin)
        publish_revision(r.pk,admin)
