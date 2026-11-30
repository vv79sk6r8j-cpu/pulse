from django.test import TestCase
from apps.calculators.models import Calculator
from apps.core.sections.models import Section
from .availability import material_availability

class AvailabilityTests(TestCase):
    def test_multiple_independent_reasons(self):
        material = Calculator.objects.get(slug="gcs")
        self.assertTrue(material_availability("calculators",material.pk)["available"])
        material.visibility = "hidden"
        material.clinical_blocked = True
        material.save()
        Section.objects.filter(key="calculators").update(enabled=False)
        result = material_availability("calculators",material.pk)
        self.assertFalse(result["available"])
        self.assertEqual({r["code"] for r in result["reasons"]},{"hidden","blocked","section"})
        material.clinical_blocked = False
        material.save()
        self.assertEqual({r["code"] for r in material_availability("calculators",material.pk)["reasons"]},{"hidden","section"})
