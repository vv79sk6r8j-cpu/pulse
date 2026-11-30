from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from apps.calculators.models import Calculator
from .editorial import RevisionRecord
from .services import create_revision, transition_revision, publish_revision, archive_material

class RestoreViewTests(TestCase):
    def test_restore_workflow(self):
        actor = get_user_model().objects.create_superuser(username="restoreui",password="test")
        self.client.force_login(actor)
        m = Calculator.objects.get(slug="gcs")
        r = create_revision("calculators",m.pk,"patch",actor,{"title":"GCS","description":"Description"},"Initial")
        transition_revision(r.pk,"review",actor)
        transition_revision(r.pk,"validated",actor)
        publish_revision(r.pk,actor)
        archive_material("calculators",m.pk,actor,"Archive")
        url = reverse("pulse_material_restore",args=["calculators",m.pk])
        self.assertContains(self.client.get(url),"1.0.0")
        self.assertEqual(self.client.post(url,{"source":r.pk,"kind":"patch","reason":"Restore"}).status_code,302)
        new = RevisionRecord.objects.get(restored_from=r)
        self.assertEqual(new.status,"draft")
        publish_url = reverse("pulse_restore_publish",args=[new.pk])
        self.assertEqual(self.client.post(publish_url,{"reason":"Approved"}).status_code,200)
        transition_revision(new.pk,"review",actor)
        transition_revision(new.pk,"validated",actor)
        self.assertEqual(self.client.post(publish_url,{"reason":"Approved"}).status_code,302)
        self.assertEqual(self.client.get("/calculators/gcs/").status_code,200)
        r.refresh_from_db()
        self.assertEqual(r.status,"archived")
