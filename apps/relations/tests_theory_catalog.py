from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from apps.clinical_content.models import Article
from apps.calculators.models import Calculator
from apps.core.sections.views import catalog_data
from apps.core.sections.models import Section
from .models import MaterialLink
from .services import create_revision, transition_revision, publish_revision
from .availability import material_availability

class TheoryCatalogTests(TestCase):
    def setUp(self):
        self.actor=get_user_model().objects.create_superuser(username="catalogtest",password="test")
        self.article=Article.objects.create(title="Catalog test article",slug="catalog-test-article",published=False)
        self.calc=Calculator.objects.filter(published=True).exclude(legacy_key="").first()
        self.snapshot={"title":self.article.title,"description":"Catalog description","clinical_enabled":True,"study_enabled":False,"clinical":[{"type":"heading","value":{"text":"Catalog clinical marker","level":"h2"}}],"study":[],"sources":[]}
        self.rev=create_revision("clinical_content",self.article.pk,"patch",self.actor,self.snapshot,"Initial")
        MaterialLink.objects.create(source_namespace="calculators", source_id=self.calc.pk, target_namespace="clinical_content", target_id=self.article.pk)

    def publish(self):
        transition_revision(self.rev.pk,"review",self.actor)
        transition_revision(self.rev.pk,"validated",self.actor)
        publish_revision(self.rev.pk,self.actor)
        self.article.refresh_from_db()

    def url(self):
        return reverse("material-clinical_content",kwargs={"slug":self.article.slug})

    def listed(self):
        return self.url() in [item["url"] for item in catalog_data().get("clinical_content",[])]

    def reverse_links(self):
        response=self.client.get(reverse("material-calculators",kwargs={"slug":self.calc.slug}))
        self.assertEqual(response.status_code,200)
        return [item["url"] for item in response.context["related"]]

    def test_catalog_and_bidirectional_links(self):
        self.assertFalse(self.listed())
        self.assertNotIn(self.url(),self.reverse_links())
        self.publish()
        self.assertTrue(self.listed())
        self.assertIn(self.url(),self.reverse_links())
        self.assertContains(self.client.get(self.url()),reverse("material-calculators",kwargs={"slug":self.calc.slug}))
        for fields in ({"visibility":"hidden"},{"clinical_blocked":True},{"visibility":"archived"}):
            with self.subTest(fields=fields):
                Article.objects.filter(pk=self.article.pk).update(**fields)
                self.assertFalse(self.listed())
                self.assertNotIn(self.url(),self.reverse_links())
                self.assertEqual(self.client.get(self.url()).status_code,404)
                Article.objects.filter(pk=self.article.pk).update(visibility="normal",clinical_blocked=False)
                self.assertTrue(self.listed())
                self.assertIn(self.url(),self.reverse_links())
        Section.objects.filter(key="clinical_content").update(enabled=False)
        self.assertFalse(self.listed())
        self.assertNotIn(self.url(),self.reverse_links())
        self.assertEqual(self.client.get(self.url()).status_code,404)

    def test_slug_change_updates_catalog_and_links(self):
        self.publish()
        old=self.url()
        self.article.slug="catalog-test-renamed"
        self.article.save()
        self.assertTrue(self.listed())
        self.assertIn(self.url(),self.reverse_links())
        self.assertNotIn(old,self.reverse_links())
        self.assertRedirects(self.client.get(old),self.url(),status_code=301)
