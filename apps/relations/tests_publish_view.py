from django.test import TestCase
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.urls import reverse
from apps.clinical_content.models import Article
from .services import create_revision, transition_revision, publish_revision

class PublishViewTests(TestCase):
    def setUp(self):
        self.actor=get_user_model().objects.create_superuser(username="publisher",password="test")
        self.client.force_login(self.actor)
        self.article=Article.objects.create(title="Publish test",slug="publish-view-test",published=False)
        self.snapshot={"title":"Publish test","description":"","clinical_enabled":True,"study_enabled":False,"clinical":[{"type":"heading","value":{"text":"Published marker","level":"h2"}}],"study":[],"sources":[]}
        self.rev=create_revision("clinical_content",self.article.pk,"patch",self.actor,self.snapshot,"Initial")
        self.url=reverse("pulse_revision_publish",args=[self.rev.pk])

    def validate(self,revision):
        transition_revision(revision.pk,"review",self.actor)
        transition_revision(revision.pk,"validated",self.actor)
        revision.refresh_from_db()

    def test_publication_confirmation_and_repeat(self):
        self.assertEqual(self.client.get(self.url).status_code,403)
        self.assertEqual(self.client.post(self.url).status_code,403)
        self.validate(self.rev)
        response=self.client.get(self.url)
        self.assertEqual(response.status_code,200)
        self.assertEqual(self.client.post(self.url,{"expected":"stale"}).status_code,200)
        self.rev.refresh_from_db()
        self.assertEqual(self.rev.status,"validated")
        self.assertEqual(self.client.post(self.url,{"expected":self.rev.updated_at.isoformat()}).status_code,302)
        self.rev.refresh_from_db()
        self.assertEqual(self.rev.status,"published")
        self.assertContains(self.client.get("/theory/publish-view-test/"),"Published marker")
        self.assertEqual(self.client.post(self.url,{"expected":self.rev.updated_at.isoformat()}).status_code,403)

    def test_permissions(self):
        self.validate(self.rev)
        user=get_user_model().objects.create_user(username="notpublisher",password="test",is_staff=True)
        user.user_permissions.add(Permission.objects.get(content_type__app_label="wagtailadmin",codename="access_admin"),Permission.objects.get(content_type__app_label="relations",codename="view_revisionrecord"))
        self.client.force_login(user)
        for response in (self.client.get(self.url),self.client.post(self.url,{"expected":self.rev.updated_at.isoformat()})):
            self.assertIn(response.status_code,(302,403))
        self.rev.refresh_from_db()
        self.assertEqual(self.rev.status,"validated")

    def test_replacement_preserves_hidden(self):
        self.validate(self.rev)
        publish_revision(self.rev.pk,self.actor)
        Article.objects.filter(pk=self.article.pk).update(visibility="hidden")
        new=create_revision("clinical_content",self.article.pk,"patch",self.actor,{**self.snapshot,"title":"Updated"},"Update")
        self.validate(new)
        url=reverse("pulse_revision_publish",args=[new.pk])
        self.assertEqual(self.client.post(url,{"expected":new.updated_at.isoformat()}).status_code,302)
        self.rev.refresh_from_db()
        new.refresh_from_db()
        self.article.refresh_from_db()
        self.assertEqual(self.rev.status,"archived")
        self.assertEqual(new.status,"published")
        self.assertEqual(self.article.visibility,"hidden")
        self.assertEqual(self.client.get("/theory/publish-view-test/").status_code,404)
