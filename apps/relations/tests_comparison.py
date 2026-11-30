from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied, ValidationError
from .editorial import RevisionRecord
from .comparison import compare_revisions, compare_values

class ComparisonTests(TestCase):
    def test_structured_changes(self):
        changes = compare_values({"formula":"a+b","old":1,"nested":{"limit":2}},{"formula":"a-b","new":3,"nested":{"limit":4}})
        self.assertEqual({c["path"]:c["kind"] for c in changes},{("formula",):"changed",("old",):"removed",("new",):"added",("nested","limit"):"changed"})
        self.assertTrue(compare_values(True,1))
        self.assertEqual(compare_values({"x":1},{"x":1}),[])
    def test_permissions_and_status(self):
        actor = get_user_model().objects.create_superuser(username="reviewer",password="test")
        ordinary = get_user_model().objects.create_user(username="ordinary")
        a = RevisionRecord.objects.create(namespace="calculators",material_id=1,version="1.0.0",status="archived")
        b = RevisionRecord.objects.create(namespace="calculators",material_id=1,version="1.1.0",status="review")
        result = compare_revisions(a.pk,b.pk,actor)
        self.assertEqual(result["left"]["status_label"],"Архивная")
        self.assertEqual(result["right"]["status_label"],"На валидации")
        with self.assertRaises(PermissionDenied):
            compare_revisions(a.pk,b.pk,ordinary)
        b.material_id = 2
        b.save()
        with self.assertRaises(ValidationError):
            compare_revisions(a.pk,b.pk,actor)
