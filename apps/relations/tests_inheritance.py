from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError, PermissionDenied
from django.urls import reverse
from apps.calculators.models import Calculator
from apps.core.sections.models import Section
from apps.core.sections.views import catalog_data
from .services import create_revision, transition_revision, publish_revision, block_revision, restore_revision

class InheritanceTests(TestCase):
    def setUp(self):
        self.actor = get_user_model().objects.create_superuser(username="reviewer", password="test")
        self.material = Calculator.objects.get(slug="gcs")
        self.url = reverse("material-calculators", kwargs={"slug":"gcs"})

    def draft(self):
        return create_revision("calculators", self.material.pk, "patch", self.actor, {"title":"GCS","description":""}, "Update")

    def validate(self, revision):
        transition_revision(revision.pk,"review",self.actor)
        transition_revision(revision.pk,"validated",self.actor)

    def test_unpublished_block_preserves_public_version(self):
        first = self.draft()
        self.validate(first)
        publish_revision(first.pk,self.actor)
        second = self.draft()
        block_revision(second.pk,self.actor,"Error in draft")
        self.material.refresh_from_db()
        self.assertEqual(self.material.effective_status,"available")
        self.assertEqual(self.client.get(self.url).status_code,200)
        with self.assertRaises(ValidationError):
            restore_revision(second.pk,"patch",self.actor,"Restore")

    def test_section_toggle_and_old_url_do_not_unblock(self):
        first = self.draft()
        self.validate(first)
        publish_revision(first.pk,self.actor)
        self.material.refresh_from_db()
        self.material.slug = "gcs-new"
        self.material.save()
        block_revision(first.pk,self.actor,"Clinical error")
        section = Section.objects.get(key="calculators")
        for enabled in (False,True):
            section.enabled = enabled
            section.save()
            self.assertEqual(self.client.get(self.url).status_code,404)
            self.assertEqual(self.client.get(reverse("material-calculators",kwargs={"slug":"gcs-new"})).status_code,404)
        second = self.draft()
        self.validate(second)
        self.assertEqual(self.client.get(self.url).status_code,404)
        self.assertNotIn(self.material.legacy_key,[item["key"] for item in catalog_data()["calculators"]])
        ordinary = get_user_model().objects.create_user(username="ordinary")
        with self.assertRaises(PermissionDenied):
            publish_revision(second.pk,ordinary,unblock_reason="Fix")
        with self.assertRaises(ValidationError):
            publish_revision(second.pk,self.actor,unblock_reason="")
        self.material.refresh_from_db()
        self.assertEqual(self.material.effective_status,"blocked")

    def test_unblock_preserves_hidden(self):
        first = self.draft()
        self.validate(first)
        publish_revision(first.pk,self.actor)
        self.material.refresh_from_db()
        self.material.visibility = "hidden"
        self.material.save()
        block_revision(first.pk,self.actor,"Clinical error")
        self.material.refresh_from_db()
        self.assertTrue(self.material.clinical_blocked)
        self.assertEqual(self.material.visibility,"hidden")
        second = self.draft()
        self.validate(second)
        publish_revision(second.pk,self.actor,unblock_reason="Corrected")
        self.material.refresh_from_db()
        self.assertFalse(self.material.clinical_blocked)
        self.assertEqual(self.material.effective_status,"hidden")
        self.assertEqual(self.client.get(self.url).status_code,404)
