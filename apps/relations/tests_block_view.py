from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from apps.calculators.models import Calculator

class BlockViewTests(TestCase):
    def test_legacy_block_requires_reason_and_confirmation(self):
        user = get_user_model().objects.create_superuser(username="blockadmin",password="test")
        self.client.force_login(user)
        material = Calculator.objects.get(slug="gcs")
        url = reverse("pulse_material_block",args=["calculators",material.pk])
        self.assertContains(self.client.get(url),"Заблокировать материал")
        for data in ({"expected":"legacy","reason":""},{"expected":"999","reason":"Ошибка"}):
            self.assertEqual(self.client.post(url,data).status_code,200)
            material.refresh_from_db()
            self.assertFalse(material.clinical_blocked)
        self.assertEqual(self.client.post(url,{"expected":"legacy","reason":"Ошибка"}).status_code,302)
        material.refresh_from_db()
        self.assertTrue(material.clinical_blocked)
        self.assertEqual(self.client.get("/calculators/gcs/").status_code,404)
