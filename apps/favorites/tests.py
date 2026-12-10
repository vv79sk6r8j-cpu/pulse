from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from django.urls import reverse
from .models import Favorite
from . import services

class FavoritesTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.a = User.objects.create_user(**{User.USERNAME_FIELD: "a@example.com"}, password="test-password")
        self.b = User.objects.create_user(**{User.USERNAME_FIELD: "b@example.com"}, password="test-password")
        self.url = reverse("favorites-api")

    @patch("apps.favorites.services.available", return_value=True)
    def test_isolation_and_idempotency(self, available):
        services.add(self.a, "calculators", "1")
        services.add(self.a, "calculators", "1")
        services.add(self.b, "calculators", "1")
        self.assertEqual(Favorite.objects.count(), 2)
        self.client.force_login(self.a)
        self.assertEqual(len(self.client.get(self.url).json()["results"]), 1)
        self.client.post(self.url, {"action":"remove","kind":"calculators","key":"1"}, content_type="application/json")
        self.assertFalse(Favorite.objects.filter(user=self.a).exists())
        self.assertTrue(Favorite.objects.filter(user=self.b).exists())

    def test_authentication_and_csrf(self):
        self.assertEqual(self.client.get(self.url).status_code, 401)
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.a)
        self.assertEqual(client.post(self.url, {"action":"merge","targets":[]}, content_type="application/json").status_code, 403)

    @patch("apps.favorites.services.available", return_value=False)
    def test_unavailable_not_imported(self, available):
        self.client.force_login(self.a)
        response = self.client.post(self.url, {"action":"merge","targets":[{"kind":"calculators","key":"1"}]}, content_type="application/json")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Favorite.objects.exists())
