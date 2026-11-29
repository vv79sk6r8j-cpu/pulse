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
        self.assertEqual(self.client.get("/twix/").status_code, 302)

    def test_admin_path(self):
        self.assertEqual(reverse("wagtailadmin_home"), "/twix/")
        self.assertEqual(reverse("admin:index"), "/twix/system/")
        self.assertEqual(self.client.get("/admin/").status_code, 404)
        self.assertEqual(self.client.get("/django-admin/").status_code, 404)
