from django.test import TestCase
from django.urls import reverse
from apps.calculators.models import Calculator
from apps.core.sections.models import Section
from .service import search_materials, normalize


class SearchTests(TestCase):
    def setUp(self):
        self.material = Calculator.objects.get(slug="sofa")
        self.material.title = "SOFA"
        self.material.description = "Оценка органной дисфункции"
        self.material.save()

    def test_normalization(self):
        self.assertEqual(normalize("  <b>ЁЖ</b>  SOFA "), "еж sofa")

    def test_exact_title_and_metadata(self):
        self.assertEqual(search_materials("sofa")[0]["url"], reverse("material-calculators", kwargs={"slug": "sofa"}))
        self.assertIn("SOFA", [item["title"] for item in search_materials("органной дисфункции")])

    def test_section_filter(self):
        self.assertTrue(search_materials("SOFA", "calculators"))
        self.assertFalse(search_materials("SOFA", "invalid"))
        self.assertTrue(all(item["namespace"] == "clinical_content" for item in search_materials("SOFA", "clinical_content")))

    def test_unavailable(self):
        for field, value in [("published", False), ("visibility", "hidden"), ("visibility", "archived"), ("clinical_blocked", True)]:
            original = getattr(self.material, field)
            setattr(self.material, field, value)
            self.material.save()
            self.assertNotIn("SOFA", [item["title"] for item in search_materials("SOFA")])
            setattr(self.material, field, original)
            self.material.save()
        Section.objects.filter(key="calculators").update(enabled=False)
        self.assertFalse(search_materials("SOFA", "calculators"))

    def test_api(self):
        url = reverse("public-search")
        self.assertEqual(self.client.get(url).json(), {"results": []})
        response = self.client.get(url, {"q": "SOFA", "section": "calculators"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["results"][0]["title"], "SOFA")
        self.assertEqual(self.client.post(url).status_code, 405)
