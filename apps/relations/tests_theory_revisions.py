from copy import deepcopy
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from apps.clinical_content.models import Article
from .services import create_revision, edit_revision, transition_revision, publish_revision, restore_revision
from .editorial import RevisionRecord

class TheoryRevisionTests(TestCase):
    def setUp(self):
        self.actor=get_user_model().objects.create_superuser(username="theoryrevision",password="test")
        self.client.force_login(self.actor)
        self.article=Article.objects.first()
        self.snapshot={"title":"Theory","description":"Description","material_type":"article","categories":"Test","tags":"Tag","population":"Adults","applicability":"","sources":[{"type":"source","value":{"title":"Source","year":2026,"url":"https://example.org"}}],"clinical_enabled":True,"study_enabled":False,"clinical":[{"type":"heading","value":{"text":"Clinical","level":"h2"}}],"study":[{"type":"heading","value":{"text":"Study","level":"h2"}}]}
        self.revision=create_revision("clinical_content",self.article.pk,"patch",self.actor,deepcopy(self.snapshot),"Initial")

    def test_validation_preserves_snapshot_and_prevents_editing(self):
        transition_revision(self.revision.pk,"review",self.actor)
        transition_revision(self.revision.pk,"validated",self.actor)
        self.revision.refresh_from_db()
        self.assertEqual(self.revision.snapshot,self.snapshot)
        with self.assertRaises(ValidationError):
            edit_revision(self.revision.pk,self.actor,{"title":"Changed"},"Change")
        self.revision.refresh_from_db()
        self.assertEqual(self.revision.status,"validated")
        self.assertEqual(self.revision.snapshot,self.snapshot)
        transition_revision(self.revision.pk,"changes",self.actor,"Correction")
        self.revision.refresh_from_db()
        self.assertIsNone(self.revision.validated_at)
        self.assertEqual(self.revision.snapshot,self.snapshot)

    def test_new_draft_inherits_full_snapshot(self):
        # Fixture represents a future published constructor revision; public publishing is not yet enabled.
        RevisionRecord.objects.filter(pk=self.revision.pk).update(status="published")
        response=self.client.post(reverse("pulse_draft_create",args=["clinical_content",self.article.pk]),{"title":"Next","description":"Description","kind":"patch","changelog_internal":"Next"})
        self.assertEqual(response.status_code,302)
        new=RevisionRecord.objects.get(namespace="clinical_content",material_id=self.article.pk,status="draft")
        self.assertEqual(new.snapshot,{**self.snapshot,"title":"Next"})
        self.assertEqual(new.version,"1.0.1")
        self.revision.refresh_from_db()
        self.assertEqual(self.revision.snapshot,self.snapshot)

    def test_restore_copies_both_modes_and_passport(self):
        # Archived constructor snapshot fixture, not a simulated successful publication.
        RevisionRecord.objects.filter(pk=self.revision.pk).update(status="archived")
        new=restore_revision(self.revision.pk,"patch",self.actor,"Restore")
        self.assertEqual(new.snapshot,self.snapshot)
        self.assertEqual(new.status,"draft")
        self.assertEqual(new.version,"1.0.1")
        changed=deepcopy(new.snapshot)
        changed["study"][0]["value"]["text"]="Changed"
        edit_revision(new.pk,self.actor,changed,"Edit")
        self.revision.refresh_from_db()
        self.assertEqual(self.revision.snapshot,self.snapshot)
        self.assertEqual(self.revision.status,"archived")

    def test_publication_and_replacement(self):
        transition_revision(self.revision.pk,"review",self.actor)
        transition_revision(self.revision.pk,"validated",self.actor)
        publish_revision(self.revision.pk,self.actor)
        url="/theory/"+self.article.slug+"/"
        self.assertContains(self.client.get(url),"Clinical")
        self.assertNotContains(self.client.get(url,{"mode":"study"}),">Study<")
        updated=deepcopy(self.snapshot)
        updated["clinical"][0]["value"]["text"]="New clinical marker"
        new=create_revision("clinical_content",self.article.pk,"patch",self.actor,updated,"Update")
        self.assertNotContains(self.client.get(url),"New clinical marker")
        transition_revision(new.pk,"review",self.actor)
        transition_revision(new.pk,"validated",self.actor)
        publish_revision(new.pk,self.actor)
        self.assertContains(self.client.get(url),"New clinical marker")
        self.revision.refresh_from_db()
        self.assertEqual(self.revision.status,"archived")
