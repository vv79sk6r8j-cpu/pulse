from unittest.mock import patch

from django.db import OperationalError
from django.test import RequestFactory, SimpleTestCase

from .views import health


class HealthTests(SimpleTestCase):
    def test_ready(self):
        with patch("apps.home.views.connection") as connection:
            cursor = connection.cursor.return_value.__enter__.return_value
            cursor.fetchone.return_value = (1,)
            response = health(RequestFactory().get("/health/"))
        cursor.execute.assert_called_once_with("SELECT 1")
        self.assertEqual(response.status_code, 200)
        self.assertJSONEqual(response.content, {"status": "ok"})
        self.assertIn("no-store", response["Cache-Control"])

    def test_database_unavailable(self):
        with patch("apps.home.views.connection") as connection:
            connection.cursor.side_effect = OperationalError("private detail")
            response = health(RequestFactory().get("/health/"))
        self.assertEqual(response.status_code, 503)
        self.assertJSONEqual(response.content, {"status": "unavailable"})
