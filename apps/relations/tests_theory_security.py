from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.exceptions import PermissionDenied, ValidationError
from django.test import TestCase
from django.urls import reverse
from apps.clinical_content.models import Article
from .services import create_revision, transition_revision, publish_revision, edit_revision

class TheorySecurityTests(TestCase):
    def setUp(self):
        User=get_user_model()
        self.admin=User.objects.create_superuser(username="securityadmin",password="test")
        self.editor=User.objects.create_user(username="securityeditor",password="test",is_staff=True)
        self.editor.user_permissions.add(*Permission.objects.filter(codename__in=["access_admin","view_revisionrecord","change_revisionrecord","view_article"]))
        self.article=Article.objects.first()
        self.snapshot={"title":"Private draft marker","description":"Draft","clinical_enabled":True,"study_enabled":False,"clinical":[{"type":"heading","value":{"text":"Visible marker","level":"h2"}}],"study":[{"type":"heading","value":{"text":"Disabled secret marker","level":"h2"}}]}
        self.revision=create_revision("clinical_content",self.article.pk,"patch",self.admin,self.snapshot,"Initial")
        self.preview=reverse("pulse_revision_preview",args=[self.revision.pk])

    def test_preview_access_and_disabled_mode(self):
        self.assertIn(self.client.get(self.preview).status_code,(302,403))
        self.client.force_login(self.editor)
        response=self.client.get(self.preview,{"mode":"study"})
        self.assertContains(response,"Visible marker")
        self.assertNotContains(response,"Disabled secret marker")
        self.assertIn("no-store",response["Cache-Control"])
        self.assertEqual(response["X-Robots-Tag"],"noindex, nofollow")
        self.editor.user_permissions.remove(Permission.objects.get(content_type__app_label="clinical_content",codename="view_article"))
        self.assertIn(self.client.get(self.preview).status_code,(302,403))

    def test_editor_cannot_validate_or_publish(self):
        transition_revision(self.revision.pk,"review",self.editor)
        with self.assertRaises(PermissionDenied):
            transition_revision(self.revision.pk,"validated",self.editor)
        with self.assertRaises(PermissionDenied):
            publish_revision(self.revision.pk,self.editor)
        with self.assertRaises(ValidationError):
            edit_revision(self.revision.pk,self.editor,self.snapshot,"Edit")
        self.revision.refresh_from_db()
        self.assertEqual(self.revision.status,"review")

    def test_public_page_does_not_expose_draft(self):
        response=self.client.get("/theory/"+self.article.slug+"/")
        self.assertNotIn(b"Private draft marker",response.content)
        self.assertNotIn(b"Disabled secret marker",response.content)
