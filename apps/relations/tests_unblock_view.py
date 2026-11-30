from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from apps.calculators.models import Calculator
from .services import block_legacy_material, create_revision, transition_revision

class UnblockViewTests(TestCase):
    def test_unblock_requires_validation_reason_and_preserves_hidden(self):
        actor = get_user_model().objects.create_superuser(username="unblockadmin",password="test")
        self.client.force_login(actor)
        m = Calculator.objects.get(slug="gcs")
        block_legacy_material("calculators",m.pk,actor,"Ошибка")
        m.refresh_from_db()
        m.visibility = "hidden"
        m.save()
        r = create_revision("calculators",m.pk,"patch",actor,{"title":"GCS","description":"Corrected"},"Correction")
        url = reverse("pulse_material_unblock",args=[r.pk])
        self.assertEqual(self.client.post(url,{"reason":"Fixed"}).status_code,200)
        transition_revision(r.pk,"review",actor)
        transition_revision(r.pk,"validated",actor)
        self.assertContains(self.client.get(url),"Опубликовать и снять блокировку")
        self.assertEqual(self.client.post(url,{"reason":""}).status_code,200)
        m.refresh_from_db()
        self.assertTrue(m.clinical_blocked)
        self.assertEqual(self.client.post(url,{"reason":"Fixed"}).status_code,302)
        m.refresh_from_db()
        r.refresh_from_db()
        self.assertFalse(m.clinical_blocked)
        self.assertEqual(m.visibility,"hidden")
        self.assertEqual(r.status,"published")
        self.assertEqual(self.client.get("/calculators/gcs/").status_code,404)
