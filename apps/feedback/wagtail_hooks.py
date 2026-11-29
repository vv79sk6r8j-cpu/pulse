from django.urls import reverse
from wagtail import hooks
from wagtail.admin.menu import Menu, SubmenuMenuItem
from apps.core.wagtail_hooks import PermissionMenuItem

@hooks.register("register_admin_menu_item")
def module_menu():
    item = PermissionMenuItem("Настройки", reverse("wagtailsettings:edit", args=["feedback", "feedbacksettings"]), name="feedback-settings", icon_name="cog", permissions=("feedback.change_feedbacksettings",))
    return SubmenuMenuItem("Обратная связь", Menu(items=[item]), name="pulse-feedback", icon_name="cog", order=208)
