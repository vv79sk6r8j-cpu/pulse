from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from apps.calculators.models import Calculator
from .editorial import MaterialVisibilityEvent
from .services import block_legacy_material

class VisibilityViewTests(TestCase):
    def test_hide_show_preserves_block(self):
        actor = get_user_model().objects.create_superuser(username="visibilityadmin",password="test")
        self.client.force_login(actor)
        m = Calculator.objects.get(slug="gcs")
        url = reverse("pulse_material_visibility",args=["calculators",m.pk])
        self.assertContains(self.client.get(url),"Скрыть материал")
        self.assertEqual(self.client.post(url,{"target":"hidden","reason":""}).status_code,200)
        self.assertEqual(self.client.post(url,{"target":"hidden","reason":"Maintenance"}).status_code,302)
        self.assertEqual(self.client.get("/calculators/gcs/").status_code,404)
        block_legacy_material("calculators",m.pk,actor,"Clinical error")
        self.assertEqual(self.client.post(url,{"target":"normal","reason":"Maintenance complete"}).status_code,302)
        m.refresh_from_db()
        self.assertEqual(m.visibility,"normal")
        self.assertTrue(m.clinical_blocked)
        self.assertEqual(self.client.get("/calculators/gcs/").status_code,404)
        self.assertEqual(MaterialVisibilityEvent.objects.filter(material_id=m.pk,namespace="calculators").count(),2)
