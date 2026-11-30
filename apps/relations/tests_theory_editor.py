from django.test import SimpleTestCase
from apps.relations.admin_views import TheoryDraftForm

class TheoryEditorTests(SimpleTestCase):
    def payload(self):
        return {"title":"Test","description":"Description","changelog_internal":"Initial","material_type":"article","clinical_enabled":"on","clinical-count":"1","clinical-0-type":"heading","clinical-0-order":"0","clinical-0-deleted":"","clinical-0-value-text":"Clinical","clinical-0-value-level":"h2","study-count":"1","study-0-type":"heading","study-0-order":"0","study-0-deleted":"","study-0-value-text":"Study","study-0-value-level":"h2","sources-count":"0","action":"save"}

    def test_disabled_mode_keeps_content(self):
        form=TheoryDraftForm(self.payload())
        self.assertTrue(form.is_valid(),form.errors)
        snapshot=form.content_snapshot()
        self.assertFalse(snapshot["study_enabled"])
        self.assertEqual(snapshot["study"][0]["value"]["text"],"Study")
        self.assertEqual(snapshot["clinical"][0]["value"]["text"],"Clinical")
        reopened=TheoryDraftForm(initial=snapshot)
        self.assertEqual(reopened.initial["study"][0].value["text"],"Study")

    def test_review_requires_active_mode(self):
        data=self.payload()
        data.pop("clinical_enabled")
        data["action"]="review"
        self.assertFalse(TheoryDraftForm(data).is_valid())

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from apps.clinical_content.models import Article
from apps.relations.services import create_revision
from apps.clinical_content.mode_copy import transfer_blocks

class TheoryTransferTests(TestCase):
    def setUp(self):
        self.actor=get_user_model().objects.create_superuser(username="transferadmin",password="test")
        self.client.force_login(self.actor)
        article=Article.objects.first()
        self.revision=create_revision("clinical_content",article.pk,"patch",self.actor,{"title":"Test","description":"Description"},"Initial")
        self.url=reverse("pulse_draft_edit",args=[self.revision.pk])

    def test_transfer_actions(self):
        for action,clinical,study in [
            ("transfer:clinical:copy:0",["Clinical"],["Study","Clinical"]),
            ("transfer:clinical:move:0",[],["Study","Clinical"]),
            ("transfer:clinical:copy:all",["Clinical"],["Study","Clinical"]),
            ("transfer:clinical:replace:all",["Clinical"],["Clinical"]),
        ]:
            with self.subTest(action=action):
                data=TheoryEditorTests().payload()
                data["action"]=action
                self.assertEqual(self.client.post(self.url,data).status_code,302)
                self.revision.refresh_from_db()
                for key,expected in [("clinical",clinical),("study",study)]:
                    self.assertEqual([x["value"]["text"] for x in self.revision.snapshot[key]],expected)
                self.assertEqual(self.client.get(self.url).status_code,200)
                self.assertFalse(self.revision.snapshot["study_enabled"])

    def test_nested_copy_independent(self):
        block={"type":"group","id":"original","value":{"content":[{"type":"heading","id":"nested","value":{"text":"Original"}}]}}
        snapshot={"clinical":[block],"study":[]}
        result=transfer_blocks(snapshot,"clinical","study")
        copied=result["study"][0]
        self.assertNotEqual(copied["id"],block["id"])
        self.assertNotEqual(copied["value"]["content"][0]["id"],"nested")
        copied["value"]["content"][0]["value"]["text"]="Changed"
        self.assertEqual(result["clinical"][0]["value"]["content"][0]["value"]["text"],"Original")
