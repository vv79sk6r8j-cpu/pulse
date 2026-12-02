from django.test import TestCase
from django.urls import reverse
from apps.calculators.models import Calculator
from .models import Section
from .views import catalog_data


class FavoritesCatalogTests(TestCase):
    def setUp(self):
        self.material = Calculator.objects.get(slug="sofa")

    def entry(self):
        return next((item for item in catalog_data().get("calculators", [])
                     if item["id"] == self.material.pk), None)

    def test_unavailable_materials(self):
        self.assertIsNotNone(self.entry())
        for field, value in [("published", False), ("visibility", "hidden"),
                             ("visibility", "archived"), ("clinical_blocked", True)]:
            with self.subTest(field=field, value=value):
                original = getattr(self.material, field)
                setattr(self.material, field, value)
                self.material.save()
                self.assertIsNone(self.entry())
                setattr(self.material, field, original)
                self.material.save()
                self.assertIsNotNone(self.entry())
        Section.objects.filter(key="calculators").update(enabled=False)
        self.assertIsNone(self.entry())

    def test_identity_survives_rename(self):
        before = self.entry()
        self.assertIsNotNone(before)
        self.material.slug = "sofa-favorites-test"
        self.material.title = "SOFA renamed"
        self.material.save()
        after = self.entry()
        self.assertEqual((before["namespace"], before["id"]),
                         (after["namespace"], after["id"]))
        self.assertEqual(after["title"], "SOFA renamed")
        self.assertEqual(after["url"], reverse("material-calculators",
                         kwargs={"slug": self.material.slug}))
        self.assertNotEqual(before["url"], after["url"])
