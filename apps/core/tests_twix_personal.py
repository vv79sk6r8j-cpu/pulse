from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse

class PersonalProfileTests(TestCase):
    def test_self_edit_only(self):
        User = get_user_model()
        actor = User.objects.create_user(username="personal")
        other = User.objects.create_user(username="other", phone="123")
        actor.user_permissions.add(Permission.objects.get(content_type__app_label="wagtailadmin", codename="access_admin"))
        self.client.force_login(actor)
        url = reverse("wagtailadmin_account")
        self.assertRedirects(self.client.get(reverse("pulse_personal")), url)
        self.assertEqual(self.client.get(url).status_code, 200)
        response = self.client.post(url, {"phone": "456", "patronymic": "Тест", "is_superuser": "1", "id": other.pk})
        self.assertRedirects(response, url)
        actor.refresh_from_db()
        other.refresh_from_db()
        self.assertEqual(actor.phone, "456")
        self.assertEqual(other.phone, "123")
        self.assertFalse(actor.is_superuser)
