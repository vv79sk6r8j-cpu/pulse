from django.urls import reverse
from wagtail import hooks
from wagtail.admin.menu import Menu, SubmenuMenuItem
from apps.core.wagtail_hooks import PermissionMenuItem

@hooks.register("register_admin_menu_item")
def module_menu():
    item = PermissionMenuItem("Настройки", reverse("wagtailsettings:edit", args=["surveys", "surveyssettings"]), name="surveys-settings", icon_name="cog", permissions=("surveys.change_surveyssettings",))
    return SubmenuMenuItem("Опросы", Menu(items=[item]), name="pulse-surveys", icon_name="cog", order=207)
