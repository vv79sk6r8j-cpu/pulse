from django.urls import reverse
from wagtail import hooks
from wagtail.admin.menu import Menu, SubmenuMenuItem
from apps.core.wagtail_hooks import PermissionMenuItem

@hooks.register("register_admin_menu_item")
def module_menu():
    item = PermissionMenuItem("Настройки", reverse("wagtailsettings:edit", args=["stories", "storiessettings"]), name="stories-settings", icon_name="cog", permissions=("stories.change_storiessettings",))
    return SubmenuMenuItem("Stories", Menu(items=[item]), name="pulse-stories", icon_name="cog", order=206)
