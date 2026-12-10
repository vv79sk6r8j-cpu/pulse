from django.test import TestCase
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.urls import reverse
from .models import FeedbackSettings, FeedbackSubmission

class FeedbackTests(TestCase):
    def setUp(self):
        self.cfg = FeedbackSettings.objects.create(enabled=True, guest_captcha=False)
        self.user = get_user_model().objects.create_user(username="feedback-user", email="profile@example.com", password="test-password")
        self.admin = get_user_model().objects.create_superuser(username="feedback-admin", email="admin@example.com", password="test-password")

    def test_disabled_type_rejects_direct_post(self):
        self.cfg.allow_errors = False
        self.cfg.save()
        self.assertEqual(self.client.post(reverse("feedback-submit", args=["error"]), {"title":"Error","description":"Details"}).status_code, 404)
        self.assertFalse(FeedbackSubmission.objects.exists())

    def test_authenticated_contact_from_profile(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("feedback-submit", args=["error"]), {"title":"Error","description":"Details","contact":"forged"})
        self.assertEqual(response.status_code, 302)
        item = FeedbackSubmission.objects.get()
        self.assertEqual(item.user, self.user)
        self.assertEqual(item.contact, "profile@example.com")

    def test_admin_processing(self):
        item = FeedbackSubmission.objects.create(kind="error", title="Error", description="Details")
        url = reverse("pulse-feedback-detail", args=[item.pk])
        self.client.force_login(self.admin)
        self.client.get(url)
        item.refresh_from_db()
        self.assertEqual(item.status, "new")
        self.client.post(url, {"action":"defer"})
        item.refresh_from_db()
        self.assertEqual(item.status, "review")
        self.client.post(url, {"action":"processed"})
        item.refresh_from_db()
        self.assertEqual(item.status, "closed")
        self.assertEqual(item.processed_by, self.admin)
        self.assertIsNotNone(item.processed_at)
