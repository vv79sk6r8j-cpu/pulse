from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from .models import Section
class BootstrapTests(TestCase):
    def test_user_model(self):
        self.assertEqual(get_user_model()._meta.label, "core.User")
    def test_health(self):
        self.assertEqual(self.client.get("/health/").status_code, 200)
    def test_section_choices(self):
        self.assertNotIn("billing", Section.Key.values)
        self.assertNotIn("banners", Section.Key.values)
    def test_admin_requires_login(self):
        self.assertEqual(self.client.get("/twix/").status_code, 302)

    def test_admin_path(self):
        self.assertEqual(reverse("wagtailadmin_home"), "/twix/")
        self.assertEqual(reverse("admin:index"), "/twix/system/")
        self.assertEqual(self.client.get("/admin/").status_code, 404)
        self.assertEqual(self.client.get("/django-admin/").status_code, 404)


class UserProfileTests(TestCase):
    def test_system_creation_exposes_personal_fields(self):
        from django.contrib import admin
        from django.contrib.admin.utils import flatten_fieldsets
        model_admin = admin.site._registry[get_user_model()]
        fields = flatten_fieldsets(model_admin.add_fieldsets)
        for field in ("last_name", "first_name", "patronymic", "email",
                      "phone", "telegram", "country", "region", "city",
                      "workplace", "job_title", "specialty", "academic_degree"):
            self.assertIn(field, fields)

    def test_personal_form_rejects_region_for_foreign_country(self):
        from .wagtail_hooks import PulsePersonalForm
        user = get_user_model().objects.create_user(username="profile-test")
        form = PulsePersonalForm({"country": "Германия", "region": "Москва"},
                                 instance=user)
        self.assertFalse(form.is_valid())
        self.assertIn("region", form.errors)

    def test_personal_form_cannot_edit_privileges(self):
        from .wagtail_hooks import PulsePersonalForm
        self.assertTrue({"is_superuser", "is_staff", "groups", "user_permissions",
                         "username", "password"}.isdisjoint(PulsePersonalForm.base_fields))


    def test_legacy_foreign_region_survives_profile_save(self):
        from .wagtail_hooks import PulsePersonalForm
        user = get_user_model().objects.create_user(
            username="legacy-region", country="Германия", region="Берлин")
        form = PulsePersonalForm({"country": "Германия", "region": "Берлин",
                                  "city": "Берлин"}, instance=user)
        self.assertTrue(form.is_valid(), form.errors)
        form.save()
        user.refresh_from_db()
        self.assertEqual(user.region, "Берлин")
        form = PulsePersonalForm({"country": "Германия", "region": ""},
                                 instance=user)
        self.assertTrue(form.is_valid(), form.errors)
        form.save()
        user.refresh_from_db()
        self.assertEqual(user.region, "")

    def test_twix_search_matches_full_name_in_any_order(self):
        User = get_user_model()
        admin = User.objects.create_superuser(username="search-admin", password="test-password")
        account = User.objects.create_user(username="search-target",
            first_name="Алексей", last_name="Иванов", patronymic="Петрович")
        self.client.force_login(admin)
        response = self.client.get(reverse("pulse_users"), {"q": "Петрович Иванов Алексей"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["page"].object_list), [account])
