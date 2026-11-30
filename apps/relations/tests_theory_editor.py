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
