from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

class AdminNavigationTests(TestCase):
    def test_superuser_can_open_admin(self):
        user = get_user_model().objects.create_superuser(username="admin", password="test-password")
        self.client.force_login(user)
        self.assertEqual(self.client.get(reverse("wagtailadmin_home")).status_code, 200)
        self.assertEqual(self.client.get(reverse("pulse_sections:index")).status_code, 200)
    def test_module_settings_urls(self):
        for module in ("banners","stories","surveys","feedback","billing"):
            self.assertTrue(reverse("wagtailsettings:edit", args=[module, module+"settings"]))
