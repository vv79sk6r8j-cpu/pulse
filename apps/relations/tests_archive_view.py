from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from apps.calculators.models import Calculator
from .services import create_revision, transition_revision, publish_revision, restore_revision, set_material_visibility

class ArchiveViewTests(TestCase):
    def test_archive_and_restore_preserves_hidden(self):
        actor = get_user_model().objects.create_superuser(username="archiveadmin",password="test")
        self.client.force_login(actor)
        m = Calculator.objects.get(slug="gcs")
        r = create_revision("calculators",m.pk,"patch",actor,{"title":"GCS","description":"Description"},"Initial")
        transition_revision(r.pk,"review",actor)
        transition_revision(r.pk,"validated",actor)
        publish_revision(r.pk,actor)
        set_material_visibility("calculators",m.pk,"hidden",actor,"Maintenance")
        url = reverse("pulse_material_archive",args=["calculators",m.pk])
        self.assertEqual(self.client.post(url,{"reason":""}).status_code,200)
        self.assertEqual(self.client.post(url,{"reason":"Archive"}).status_code,302)
        r.refresh_from_db()
        self.assertEqual(r.status,"archived")
        self.assertEqual(self.client.get("/calculators/gcs/").status_code,404)
        new = restore_revision(r.pk,"patch",actor,"Restore")
        transition_revision(new.pk,"review",actor)
        transition_revision(new.pk,"validated",actor)
        publish_revision(new.pk,actor,restore_reason="Approved")
        m.refresh_from_db()
        self.assertEqual(m.visibility,"hidden")
        self.assertEqual(self.client.get("/calculators/gcs/").status_code,404)
