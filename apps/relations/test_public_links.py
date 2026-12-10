from django.test import TestCase
from django.db import IntegrityError, transaction
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.urls import reverse
from django.test import RequestFactory
from django.core.exceptions import PermissionDenied
from .link_admin import link_editor
from apps.calculators.models import Calculator
from apps.clinical_content.models import Article
from apps.core.sections.models import Section
from .models import MaterialLink
from .public_links import related_materials


class PublicLinkTests(TestCase):
    def setUp(self):
        self.article = Article.objects.get(slug="pe")
        self.sofa = Calculator.objects.get(slug="sofa")
        self.gcs = Calculator.objects.get(slug="gcs")
        self.link = MaterialLink.objects.create(source_namespace="calculators", source_id=self.sofa.pk, target_namespace="clinical_content", target_id=self.article.pk, position=20, target_description="Test description")
        self.other = MaterialLink.objects.create(source_namespace="calculators", source_id=self.gcs.pk, target_namespace="clinical_content", target_id=self.article.pk, position=10)

    def test_order_and_reverse(self):
        items = related_materials("clinical_content", self.article)
        self.assertEqual([x["title"] for x in items], [self.gcs.title, self.sofa.title])
        self.assertEqual(items[1]["description"], "Test description")
        self.assertEqual(related_materials("calculators", self.sofa)[0]["title"], self.article.title)

    def test_hidden_both_directions(self):
        self.link.visible = False
        self.link.save()
        self.assertEqual(len(related_materials("clinical_content", self.article)), 1)
        self.assertEqual(related_materials("calculators", self.sofa), [])

    def test_target_availability(self):
        for field, value in [("published", False), ("clinical_blocked", True), ("visibility", "hidden"), ("visibility", "archived")]:
            original = getattr(self.sofa, field)
            setattr(self.sofa, field, value)
            self.sofa.save()
            self.assertEqual(len(related_materials("clinical_content", self.article)), 1)
            setattr(self.sofa, field, original)
            self.sofa.save()
        Section.objects.filter(key="calculators").update(enabled=False)
        self.assertEqual(related_materials("clinical_content", self.article), [])

    def test_unavailable_source(self):
        self.article.clinical_blocked = True
        self.article.save()
        self.assertEqual(related_materials("clinical_content", self.article), [])
        self.assertEqual(related_materials("calculators", self.sofa), [])

    def test_slug_change(self):
        self.sofa.slug = "sofa-renamed"
        self.sofa.save()
        self.assertEqual(related_materials("clinical_content", self.article)[1]["url"], reverse("material-calculators", kwargs={"slug": "sofa-renamed"}))

    def test_duplicate(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            MaterialLink.objects.create(source_namespace="calculators", source_id=self.sofa.pk, target_namespace="clinical_content", target_id=self.article.pk)

    def test_validator_required(self):
        user = get_user_model().objects.create_user(username="link-editor", password="test-password", is_staff=True)
        user.user_permissions.add(*Permission.objects.filter(codename__in=["access_admin", "view_revisionrecord", "change_article", "change_materiallink"]))
        request = RequestFactory().post("/", {"action": "delete"})
        request.user = user
        self.assertTrue(user.has_perm("relations.view_revisionrecord"))
        self.assertTrue(user.has_perm("clinical_content.change_article"))
        self.assertFalse(user.has_perm("relations.validate_revisionrecord"))
        with self.assertRaises(PermissionDenied):
            link_editor(request, "clinical_content", self.article.pk, self.link.pk)
        self.assertTrue(MaterialLink.objects.filter(pk=self.link.pk).exists())


    def test_twix_roundtrip(self):
        actor = get_user_model().objects.create_superuser(username="link-admin", password="test")
        self.client.force_login(actor)
        self.link.delete()
        add = reverse("pulse_link_add", args=["clinical_content", self.article.pk])
        self.assertEqual(self.client.get(add).status_code, 200)
        response = self.client.post(add, {"target": "calculators:"+str(self.sofa.pk), "position": 5, "visible": "on", "description": "Roundtrip", "reverse_description": "Roundtrip"})
        self.assertRedirects(response, reverse("pulse_material_card", args=["clinical_content", self.article.pk]))
        link = MaterialLink.objects.get(source_namespace="calculators", source_id=self.sofa.pk, target_namespace="clinical_content", target_id=self.article.pk)
        card = reverse("pulse_material_card", args=["calculators", self.sofa.pk])
        self.assertContains(self.client.get(card), "Roundtrip")
        edit = reverse("pulse_link_edit", args=["calculators", self.sofa.pk, link.pk])
        self.assertRedirects(self.client.post(edit, {"target": "clinical_content:"+str(self.article.pk), "position": 7, "description": "Updated"}), card)
        link.refresh_from_db()
        self.assertFalse(link.visible)
        self.assertEqual(link.position, 7)
        self.assertEqual(link.source_description, "Updated")
        self.assertRedirects(self.client.post(edit, {"action": "delete"}), card)
        self.assertFalse(MaterialLink.objects.filter(pk=link.pk).exists())
