from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from .editorial import RevisionRecord

class CompareViewTests(TestCase):
    def test_compare_page(self):
        actor = get_user_model().objects.create_superuser(username="reviewer",password="test")
        a = RevisionRecord.objects.create(namespace="calculators",material_id=1,version="1.0.0",status="published",snapshot={"title":"Old"})
        b = RevisionRecord.objects.create(namespace="calculators",material_id=1,version="1.1.0",status="review",snapshot={"title":"New"})
        self.client.force_login(actor)
        url = reverse("pulse_revision_compare",args=["calculators",1])
        response = self.client.get(url)
        self.assertEqual(response.status_code,200)
        self.assertContains(response,"1.0.0 — Опубликована")
        self.assertContains(response,"1.1.0 — На валидации")
        self.assertContains(response,"Old")
        self.assertContains(response,"New")
        self.assertEqual(self.client.get(url,{"left":999999}).status_code,404)
