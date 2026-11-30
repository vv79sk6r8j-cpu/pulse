from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from apps.calculators.models import Calculator
from .services import create_revision, transition_revision, publish_revision, restore_revision

class RestoreMaterialTests(TestCase):
    def test_restore_requires_new_validation(self):
        actor = get_user_model().objects.create_superuser(username="restoreadmin",password="test")
        material = Calculator.objects.get(slug="gcs")
        def validate(r):
            transition_revision(r.pk,"review",actor)
            transition_revision(r.pk,"validated",actor)
        first = create_revision("calculators",material.pk,"patch",actor,{"title":"GCS","description":""},"First")
        validate(first)
        publish_revision(first.pk,actor)
        second = create_revision("calculators",material.pk,"patch",actor,{"title":"GCS","description":"Second"},"Second")
        validate(second)
        publish_revision(second.pk,actor)
        material.refresh_from_db()
        material.visibility = "archived"
        material.save()
        restored = restore_revision(first.pk,"patch",actor,"Restore")
        self.assertEqual(restored.restored_from_id,first.pk)
        self.assertEqual(restored.version,"1.0.2")
        with self.assertRaises(ValidationError):
            publish_revision(restored.pk,actor,restore_reason="Restore")
        self.assertEqual(self.client.get("/calculators/gcs/").status_code,404)
        validate(restored)
        publish_revision(restored.pk,actor,restore_reason="Restore")
        material.refresh_from_db()
        self.assertEqual(material.effective_status,"available")
        self.assertEqual(self.client.get("/calculators/gcs/").status_code,200)
        first.refresh_from_db()
        self.assertEqual(first.status,"archived")
