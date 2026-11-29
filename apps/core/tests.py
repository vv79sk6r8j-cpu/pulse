from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from .models import Section
class BootstrapTests(TestCase):
    def test_user_model(self):
        self.assertEqual(get_user_model()._meta.label, "core.User")
    def test_health(self):
        self.assertEqual(self.client.get("/health/").status_code, 200)
    def test_section_choices(self):
        self.assertNotIn("billing", Section.Key.values)
        self.assertNotIn("banners", Section.Key.values)
    def test_admin_requires_login(self):
        self.assertEqual(self.client.get("/admin/").status_code, 302)
