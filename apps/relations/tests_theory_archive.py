from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from apps.clinical_content.models import Article
from apps.core.sections.views import catalog_data
from .editorial import RevisionRecord
from .services import create_revision, transition_revision, publish_revision

class TheoryArchiveTests(TestCase):
    def test_archive_and_restore_full_article(self):
        actor=get_user_model().objects.create_superuser(username="theoryarchive",password="test")
        self.client.force_login(actor)
        article=Article.objects.create(title="Archive theory",slug="archive-theory-test",published=False)
        snapshot={"title":article.title,"description":"Description","clinical_enabled":True,"study_enabled":True,"clinical":[{"type":"heading","value":{"text":"Clinical archive marker","level":"h2"}}],"study":[{"type":"heading","value":{"text":"Study archive marker","level":"h2"}}],"sources":[{"type":"source","value":{"title":"Archive source","year":2026,"url":"https://example.org"}}]}
        rev=create_revision("clinical_content",article.pk,"patch",actor,snapshot,"Initial")
        transition_revision(rev.pk,"review",actor)
        transition_revision(rev.pk,"validated",actor)
        publish_revision(rev.pk,actor)
        url=reverse("material-clinical_content",kwargs={"slug":article.slug})
        self.assertContains(self.client.get(url),"Clinical archive marker")
        archive=reverse("pulse_material_archive",args=["clinical_content",article.pk])
        self.assertEqual(self.client.post(archive,{"reason":"Archive test"}).status_code,302)
        rev.refresh_from_db()
        self.assertEqual(rev.status,"archived")
        self.assertEqual(self.client.get(url).status_code,404)
        self.assertNotIn(url,[item["url"] for item in catalog_data()["clinical_content"]])
        restore=reverse("pulse_material_restore",args=["clinical_content",article.pk])
        self.assertEqual(self.client.post(restore,{"source":rev.pk,"kind":"patch","reason":"Restore test"}).status_code,302)
        new=RevisionRecord.objects.get(namespace="clinical_content",material_id=article.pk,status="draft")
        self.assertEqual(new.snapshot,snapshot)
        self.assertEqual(new.version,"1.0.1")
        self.assertEqual(new.restored_from_id,rev.pk)
        publish=reverse("pulse_restore_publish",args=[new.pk])
        self.client.post(publish,{"reason":"Restore test"})
        new.refresh_from_db()
        self.assertEqual(new.status,"draft")
        self.assertEqual(self.client.get(url).status_code,404)
        transition_revision(new.pk,"review",actor)
        transition_revision(new.pk,"validated",actor)
        self.assertEqual(self.client.post(publish,{"reason":"Restore test"}).status_code,302)
        new.refresh_from_db()
        rev.refresh_from_db()
        article.refresh_from_db()
        self.assertEqual(new.status,"published")
        self.assertEqual(rev.status,"archived")
        self.assertEqual(rev.snapshot,snapshot)
        self.assertEqual(article.visibility,"normal")
        self.assertContains(self.client.get(url),"Clinical archive marker")
        self.assertContains(self.client.get(url,{"mode":"study"}),"Study archive marker")
        self.assertContains(self.client.get(url),"Archive source")
        self.assertIn(url,[item["url"] for item in catalog_data()["clinical_content"]])
