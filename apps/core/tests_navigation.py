from django.test import TestCase
from django.urls import reverse
from .models import Section

class NavigationTests(TestCase):
    def test_seeded_sections_and_routes(self):
        for key in Section.Key.values:
            self.assertEqual(self.client.get(reverse("section-"+key)).status_code, 200)
    def test_disabled_section_returns_404(self):
        Section.objects.filter(key="pocus").update(enabled=False)
        self.assertEqual(self.client.get("/pocus/").status_code, 404)
        self.assertNotContains(self.client.get("/"), 'href="/pocus/"')
    def test_hidden_section_remains_accessible(self):
        Section.objects.filter(key="pocus").update(show_in_navigation=False)
        self.assertEqual(self.client.get("/pocus/").status_code, 200)
        self.assertNotContains(self.client.get("/"), 'href="/pocus/"')

    def test_disabled_detail(self):
        Section.objects.filter(key='calculators').update(enabled=False)
        self.assertEqual(self.client.get('/calculators/gcs/').status_code, 404)
