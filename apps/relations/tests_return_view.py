from django.test import TestCase
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.urls import reverse
from .editorial import RevisionRecord
from .services import transition_revision
from apps.calculators.models import Calculator

class ReturnViewTests(TestCase):
    def test_editor_can_return_but_not_validate(self):
        admin = get_user_model().objects.create_superuser(username="returnadmin",password="test")
        editor = get_user_model().objects.create_user(username="returned",is_staff=True)
        editor.user_permissions.add(*Permission.objects.filter(content_type__app_label="relations",codename__in=["view_revisionrecord","change_revisionrecord"]))
        editor.user_permissions.add(Permission.objects.get(content_type__app_label="wagtailadmin",codename="access_admin"))
        r = RevisionRecord.objects.create(namespace="calculators",material_id=Calculator.objects.get(slug="gcs").pk,version="1.0.0",status="review")
        transition_revision(r.pk,"validated",admin)
        self.client.force_login(editor)
        url = reverse("pulse_revision_review",args=[r.pk])
        # Editorial permissions alone must not grant access to another section.
        self.assertIn(self.client.get(url).status_code, (302, 403))
        self.assertIn(self.client.post(url, {"decision": "changes", "notes": "Denied"}).status_code, (302, 403))
        r.refresh_from_db()
        self.assertEqual(r.status, "validated")
        editor.user_permissions.add(Permission.objects.get(
            content_type__app_label="calculators", codename="view_calculator"))
        self.assertContains(self.client.get(url),"Возврат аннулирует")
        self.assertEqual(self.client.post(url,{"decision":"validated"}).status_code,403)
        self.assertEqual(self.client.post(url,{"decision":"changes","notes":"Correction"}).status_code,302)
        r.refresh_from_db()
        self.assertEqual(r.status,"changes")
        self.assertIsNone(r.validated_at)

        self.assertEqual(self.client.get(url).status_code,200)
        self.assertEqual(self.client.post(url,{"decision":"changes","notes":"Again"}).status_code,403)
