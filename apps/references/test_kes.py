from django.test import TestCase

from apps.references.models import KESRegion, KESGroup, KESEntry


class KESModelTests(TestCase):
    def setUp(self):
        self.region = KESRegion.objects.create(code="78", title="Санкт-Петербург")

    def test_region_disabled_by_default(self):
        self.assertFalse(self.region.enabled)

    def test_model_constraints(self):
        self.assertIn("kes_unique_group", [c.name for c in KESGroup._meta.constraints])
        self.assertIn("kes_valid_period", [c.name for c in KESGroup._meta.constraints])
        self.assertIn("kes_unique_group_code", [c.name for c in KESEntry._meta.constraints])

    def test_multiple_nomenclature_codes(self):
        entry = KESEntry(code="нК0388", normalized_code="нк0388",
                         title="Сочетанная анестезия",
                         nomenclature_codes=["B01.003.004.011", "B01.003.004.002"])
        self.assertEqual(len(entry.nomenclature_codes), 2)
