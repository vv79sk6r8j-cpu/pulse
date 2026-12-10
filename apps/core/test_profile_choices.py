from django.test import TestCase
from apps.core.models import User
from apps.core.wagtail_hooks import PulsePersonalForm
from apps.core.admin import SystemUserChangeForm, SystemUserCreationForm
from apps.core.users.specialties import DEFAULT_SPECIALTY

class ProfileChoiceTests(TestCase):
    def test_shared_choices(self):
        for form in (PulsePersonalForm(), SystemUserChangeForm(), SystemUserCreationForm()):
            for name in ("country", "region", "specialty"):
                if name in form.fields:
                    self.assertTrue(form.fields[name].choices)
            if "specialty" in form.fields:
                self.assertEqual(form.initial["specialty"], DEFAULT_SPECIALTY)

    def test_reject_arbitrary_specialty(self):
        form = PulsePersonalForm(data={"specialty": "invented"})
        self.assertFalse(form.is_valid())
        self.assertIn("specialty", form.errors)

    def test_region_requires_russia(self):
        form = PulsePersonalForm(data={"country": "Германия", "region": "Москва"})
        self.assertFalse(form.is_valid())
        self.assertIn("region", form.errors)

    def test_legacy_value_preserved(self):
        user = User.objects.create_user(username="legacy-profile", specialty="Старое значение")
        form = PulsePersonalForm(data={"specialty": user.specialty}, instance=user)
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.save().specialty, "Старое значение")

    def test_expanded_country_choices(self):
        from apps.core.users.profile_choices import COUNTRIES
        self.assertEqual(COUNTRIES[0], "Россия")
        self.assertEqual(len(COUNTRIES), len(set(COUNTRIES)))
        self.assertGreaterEqual(len(COUNTRIES), 195)
        for country in ("Армения", "Филиппины", "Чили", "Катар"):
            form = PulsePersonalForm(data={"country": country})
            self.assertTrue(form.is_valid(), form.errors)

    def test_reject_arbitrary_country(self):
        form = PulsePersonalForm(data={"country": "invented"})
        self.assertFalse(form.is_valid())
        self.assertIn("country", form.errors)

    def test_existing_foreign_region_preserved_unless_explicitly_cleared(self):
        user = User.objects.create_user(username="foreign-profile", country="Германия", region="Москва")
        form = PulsePersonalForm(data={"country": user.country, "region": user.region}, instance=user)
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.save().region, "Москва")
        user.refresh_from_db()
        form = PulsePersonalForm(data={"country": user.country, "region": ""}, instance=user)
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.save().region, "")

    def test_legacy_gender_and_degree_preserved_and_replaceable(self):
        user = User.objects.create_user(username="legacy-closed", gender="legacy", academic_degree="legacy")
        form = PulsePersonalForm(data={"gender": "legacy", "academic_degree": "legacy"}, instance=user)
        self.assertTrue(form.is_valid(), form.errors)
        form.save()
        user.refresh_from_db()
        self.assertEqual((user.gender, user.academic_degree), ("legacy", "legacy"))
        form = PulsePersonalForm(data={"gender": "male", "academic_degree": "candidate"}, instance=user)
        self.assertTrue(form.is_valid(), form.errors)
        form.save()
        user.refresh_from_db()
        self.assertEqual((user.gender, user.academic_degree), ("male", "candidate"))
        form = PulsePersonalForm(data={"gender": "legacy", "academic_degree": "legacy"}, instance=user)
        self.assertFalse(form.is_valid())
        self.assertIn("gender", form.errors)
        self.assertIn("academic_degree", form.errors)
