from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied, ValidationError
from apps.calculators.models import Calculator
from .services import block_legacy_material
from .editorial import MaterialBlockEvent, RevisionRecord

class LegacyBlockTests(TestCase):
    def test_block_without_revision(self):
        actor = get_user_model().objects.create_superuser(username="reviewer",password="test")
        material = Calculator.objects.get(slug="gcs")
        with self.assertRaises(ValidationError):
            block_legacy_material("calculators",material.pk,actor,"")
        block_legacy_material("calculators",material.pk,actor,"Clinical error")
        material.refresh_from_db()
        self.assertEqual(material.effective_status,"blocked")
        self.assertEqual(MaterialBlockEvent.objects.get().reason,"Clinical error")
        self.assertFalse(RevisionRecord.objects.filter(namespace="calculators",material_id=material.pk).exists())
        self.assertEqual(self.client.get("/calculators/gcs/").status_code,404)
