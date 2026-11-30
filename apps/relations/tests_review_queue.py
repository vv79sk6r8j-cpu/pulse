from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from .editorial import RevisionRecord

class ReviewQueueTests(TestCase):
    def test_queue_and_filter(self):
        actor = get_user_model().objects.create_superuser(username="queueadmin",password="test")
        RevisionRecord.objects.create(namespace="calculators",material_id=1,version="1.0.0",status="review",snapshot={"title":"Test queue"})
        self.client.force_login(actor)
        url = reverse("pulse_review_queue")
        self.assertContains(self.client.get(url),"Test queue")
        self.assertNotContains(self.client.get(url,{"namespace":"documents"}),"Test queue")
        self.assertNotContains(self.client.get(url,{"status":"validated"}),"Test queue")
