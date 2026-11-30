from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from apps.calculators.models import Calculator
from .editorial import RevisionRecord

class MaterialCreateTests(TestCase):
    def test_create_and_duplicate(self):
        actor = get_user_model().objects.create_superuser(username="newmaterial",password="test")
        self.client.force_login(actor)
        url = reverse("pulse_material_create")
        data = {"namespace":"calculators","slug":"new-test","title":"New test","description":"Draft","changelog_internal":"Initial"}
        self.assertEqual(self.client.post(url,data).status_code,302)
        m = Calculator.objects.get(slug="new-test")
        r = RevisionRecord.objects.get(namespace="calculators",material_id=m.pk)
        self.assertEqual(r.version,"1.0.0")
        self.assertEqual(r.status,"draft")
        self.assertFalse(m.published)
        self.assertEqual(self.client.get("/calculators/new-test/").status_code,404)
        self.assertEqual(self.client.post(url,data).status_code,200)
        self.assertEqual(Calculator.objects.filter(slug="new-test").count(),1)
