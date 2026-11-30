from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from apps.calculators.models import Calculator
from .services import create_revision

class MaterialCardTests(TestCase):
    def test_card_history(self):
        actor = get_user_model().objects.create_superuser(username="cardadmin",password="test")
        self.client.force_login(actor)
        m = Calculator.objects.get(slug="gcs")
        create_revision("calculators",m.pk,"patch",actor,{"title":"GCS","description":"Description"},"Initial")
        url = reverse("pulse_material_card",args=["calculators",m.pk])
        response = self.client.get(url)
        self.assertContains(response,"1.0.0")
        self.assertContains(response,"Черновик")
        self.assertContains(response,"Клиническая блокировка")
        self.assertContains(response,"Сравнить редакции")
        self.assertIn(url,str(m.material_card_link()))
