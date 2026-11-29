from django.urls import reverse
from wagtail import hooks
from wagtail.admin.menu import Menu, MenuItem, SubmenuMenuItem
from wagtail.admin.viewsets.model import ModelViewSet
from .models import Section

class SectionViewSet(ModelViewSet):
    model = Section
    icon = "list-ul"
    add_to_admin_menu = False
    menu_label = "Разделы платформы"
    list_display = ["title", "key", "enabled", "show_in_navigation", "position"]
    form_fields = ["key", "title", "description", "icon", "position", "enabled", "show_in_navigation"]

@hooks.register("register_admin_viewset")
def register_sections():
    return SectionViewSet("pulse_sections")

class PermissionMenuItem(MenuItem):
    def __init__(self, *args, permissions=(), **kwargs):
        self.permissions = permissions
        super().__init__(*args, **kwargs)
    def is_shown(self, request):
        return request.user.is_superuser or any(request.user.has_perm(p) for p in self.permissions)

@hooks.register("register_admin_menu_item")
def core_menu():
    items = [
        PermissionMenuItem("Разделы", reverse("pulse_sections:index"), name="pulse-sections", icon_name="list-ul", permissions=("core.view_section", "core.change_section")),
        PermissionMenuItem("Пользователи", reverse("wagtailusers_users:index"), name="pulse-users", icon_name="user", permissions=("core.add_user","core.change_user","core.delete_user","core.view_user")),
        PermissionMenuItem("Роли и права", reverse("wagtailusers_groups:index"), name="pulse-roles", icon_name="group", permissions=("auth.add_group","auth.change_group","auth.delete_group","auth.view_group")),
    ]
    return SubmenuMenuItem("Core", Menu(items=items), name="pulse-core", icon_name="cog", order=100)
