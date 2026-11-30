from django.test import TestCase
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from apps.core.roles import sync_editorial_roles, ROLES

class EditorialRoleTests(TestCase):
    def test_baseline_and_idempotence(self):
        sync_editorial_roles()
        sync_editorial_roles()
        for name,codes in ROLES.items():
            group=Group.objects.get(name=name)
            user=get_user_model().objects.create_user(username=name)
            user.groups.add(group)
            self.assertEqual(user.get_all_permissions(),codes)
            self.assertFalse(user.is_superuser)
            self.assertFalse(user.has_perm("auth.change_group"))
            self.assertFalse(user.has_perm("core.change_user"))
        self.assertFalse(Group.objects.filter(name="Публикатор").exists())
