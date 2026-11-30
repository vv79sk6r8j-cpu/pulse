from django.test import TestCase
from django.urls import reverse
from apps.calculators.models import Calculator
from apps.core.sections.views import catalog_data

class VisibilityTests(TestCase):
    def test_nonpublic_materials(self):
        material = Calculator.objects.get(slug="gcs")
        for status in ("hidden", "blocked", "archived"):
            material.visibility = status if status != "blocked" else "normal"
            material.clinical_blocked = status == "blocked"
            material.save()
            self.assertEqual(material.effective_status, status)
            self.assertEqual(self.client.get(reverse("material-calculators", kwargs={"slug":material.slug})).status_code, 404)
            self.assertNotIn(material.legacy_key, [item["key"] for item in catalog_data()["calculators"]])
        material.visibility = "normal"
        material.save()
        self.assertEqual(material.effective_status, "available")
        self.assertEqual(self.client.get(reverse("material-calculators", kwargs={"slug":material.slug})).status_code, 200)
