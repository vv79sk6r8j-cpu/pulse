from django.urls import reverse
from wagtail import hooks
from wagtail.admin.menu import Menu, SubmenuMenuItem
from apps.core.wagtail_hooks import PermissionMenuItem

@hooks.register("register_admin_menu_item")
def module_menu():
    item = PermissionMenuItem("Настройки", reverse("wagtailsettings:edit", args=["billing", "billingsettings"]), name="billing-settings", icon_name="cog", permissions=("billing.change_billingsettings",))
    return SubmenuMenuItem("Оплаты и подписки", Menu(items=[item]), name="pulse-billing", icon_name="cog", order=209)
