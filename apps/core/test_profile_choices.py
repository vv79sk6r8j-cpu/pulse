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
