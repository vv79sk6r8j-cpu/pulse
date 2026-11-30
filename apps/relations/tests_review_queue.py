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

        RevisionRecord.objects.create(namespace="documents",material_id=1,version="1.0.0",status="draft",snapshot={"title":"Draft document"})
        RevisionRecord.objects.create(namespace="pocus",material_id=1,version="1.0.0",status="review",snapshot={"title":"POCUS test"})
        response = self.client.get(url,{"status":"all","namespace":["calculators","documents"]})
        self.assertContains(response,"Test queue")
        self.assertContains(response,"Draft document")
        self.assertNotContains(response,"POCUS test")
        response = self.client.get(url,{"status":"all"})
        self.assertContains(response,"Draft document")
        self.assertContains(response,"POCUS test")

        response = self.client.get(url,{"status":["review","draft"],"namespace":["calculators","documents"]})
        self.assertContains(response,"Test queue")
        self.assertContains(response,"Draft document")
        self.assertNotContains(response,"POCUS test")
        self.assertContains(self.client.get(url,{"filters":"1"}),"Draft document")
        self.assertNotContains(self.client.get(url),"Draft document")
