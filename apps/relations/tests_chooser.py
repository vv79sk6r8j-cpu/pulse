from django.test import TestCase
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.urls import reverse
from apps.calculators.models import Calculator
from apps.clinical_content.models import Article

class MaterialSearchTests(TestCase):
    def setUp(self):
        self.actor = get_user_model().objects.create_superuser(username="chooser",password="test")
        self.client.force_login(self.actor)
        self.calc = Calculator.objects.create(pk=98765,title="Unique oxygen calculator",slug="oxygen-chooser-test",published=False)
        self.article = Article.objects.create(pk=98765,title="Unique oxygen article",slug="oxygen-article-test",published=False)
        self.url = reverse("pulse_material_search")

    def search(self, **params):
        response = self.client.get(self.url,params)
        self.assertEqual(response.status_code,200)
        return response.json()["results"]

    def test_identifiers_and_sections(self):
        for query in ("Unique oxygen calculator","oxygen-chooser-test","https://pulse-air.ru/calculators/oxygen-chooser-test/","98765"):
            with self.subTest(query=query):
                self.assertIn(self.calc.pk,[x["id"] for x in self.search(q=query,namespace="calculators")])
        self.assertEqual({x["namespace"] for x in self.search(q="98765",exact_id="1")},{"calculators","clinical_content"})
        result = self.search(q="98765",namespace="calculators",exact_id="1")
        self.assertEqual(len(result),1)
        self.assertFalse(result[0]["available"])
        self.assertTrue(result[0]["status"])

    def test_permissions(self):
        user = get_user_model().objects.create_user(username="limitedchooser",password="test",is_staff=True)
        user.user_permissions.add(Permission.objects.get(content_type__app_label="wagtailadmin",codename="access_admin"))
        self.client.force_login(user)
        self.assertEqual(self.client.get(self.url).status_code,403)
        user.user_permissions.add(Permission.objects.get(content_type__app_label="relations",codename="view_revisionrecord"),Permission.objects.get(content_type__app_label="calculators",codename="view_calculator"))
        self.assertEqual({x["namespace"] for x in self.search(q="98765",exact_id="1")},{"calculators"})

    def test_slug_scope(self):
        from django.db import IntegrityError, transaction
        self.article.slug = self.calc.slug
        self.article.save()
        results = self.search(q=self.calc.slug)
        self.assertEqual({x["namespace"] for x in results},{"calculators","clinical_content"})
        self.assertEqual(len({x["url"] for x in results}),2)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Calculator.objects.create(title="Duplicate slug",slug=self.calc.slug,published=False)

    def test_twix_search_links_to_material_card(self):
        response = self.client.get(reverse("pulse_twix_search"), {"q": "oxygen-chooser-test"})
        self.assertContains(response, reverse("pulse_material_card", args=["calculators", self.calc.pk]))
        self.assertContains(response, self.calc.title)
        self.assertNotContains(response, self.article.title)
