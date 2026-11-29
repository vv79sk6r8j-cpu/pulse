from django.urls import reverse
from wagtail import hooks
from wagtail.admin.menu import Menu, SubmenuMenuItem
from apps.core.wagtail_hooks import PermissionMenuItem

@hooks.register("register_admin_menu_item")
def module_menu():
    item = PermissionMenuItem("Настройки", reverse("wagtailsettings:edit", args=["banners", "bannerssettings"]), name="banners-settings", icon_name="cog", permissions=("banners.change_bannerssettings",))
    return SubmenuMenuItem("Баннеры", Menu(items=[item]), name="pulse-banners", icon_name="cog", order=205)
