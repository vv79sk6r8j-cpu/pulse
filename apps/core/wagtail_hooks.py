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


@hooks.register("construct_main_menu")
def organize_pulse_menu(request, menu_items):
    # Reuse existing menu objects so their permission checks remain intact.
    by_name = {item.name: item for item in menu_items}
    def group(label, name, icon, order, children):
        visible = [item for item in children if item.is_shown(request)]
        if visible:
            menu_items.append(SubmenuMenuItem(label, Menu(items=visible),
                name=name, icon_name=icon, order=order))
    from wagtail.snippets.models import get_snippet_models
    labels = {"clinical_content": "Теория", "calculators": "Шкалы и расчёты",
              "pocus": "POCUS", "documents": "Документы", "references": "Справочники"}
    content = []
    for app_label, label in labels.items():
        for model in get_snippet_models():
            if model._meta.app_label != app_label:
                continue
            opts = model._meta
            content.append(PermissionMenuItem(label,
                reverse(f"wagtailsnippets_{opts.app_label}_{opts.model_name}:list"),
                name=f"pulse-content-{app_label}", icon_name="doc-full",
                permissions=(f"{app_label}.view_{opts.model_name}",
                             f"{app_label}.change_{opts.model_name}",
                             f"{app_label}.add_{opts.model_name}")))
    group("Контент", "pulse-content", "folder-open-inverse", 110, content)
    for label, name, icon, order, names in [
        ("Редакция", "pulse-editorial", "tasks", 120, ("pulse-create-material", "pulse-review")),
        ("Коммуникации", "pulse-communications", "mail", 130,
         ("pulse-banners", "pulse-stories", "pulse-surveys", "pulse-feedback", "pulse-billing")),
        ("Медиатека", "pulse-media", "image", 140, ("images", "documents")),
    ]:
        children = [by_name[n] for n in names if n in by_name]
        for item in children:
            menu_items.remove(item)
        group(label, name, icon, order, children)
    if "pulse-core" in by_name:
        by_name["pulse-core"].label = "Система"
        by_name["pulse-core"].order = 990
    if request.user.is_superuser:
        menu_items.append(MenuItem("Django Admin", reverse("admin:index"),
            name="pulse-system-admin", icon_name="cog", order=995))
