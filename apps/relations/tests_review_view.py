from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from .editorial import RevisionRecord

class ReviewViewTests(TestCase):
    def test_return_requires_comment(self):
        actor = get_user_model().objects.create_superuser(username="validator",password="test")
        r = RevisionRecord.objects.create(namespace="calculators",material_id=1,version="1.0.0",status="review",snapshot={"title":"Test"})
        url = reverse("pulse_revision_review",args=[r.pk])
        self.client.force_login(actor)
        self.assertEqual(self.client.get(url).status_code,200)
        self.assertContains(self.client.post(url,{"decision":"changes"}),"Укажите причину")
        r.refresh_from_db()
        self.assertEqual(r.status,"review")
        self.assertEqual(self.client.post(url,{"decision":"changes","notes":"Уточнить источник"}).status_code,302)
        r.refresh_from_db()
        self.assertEqual(r.status,"changes")
        self.assertEqual(r.review_notes,"Уточнить источник")
