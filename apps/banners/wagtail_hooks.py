from django.urls import reverse
from wagtail import hooks
from wagtail.admin.menu import Menu, SubmenuMenuItem
from apps.core.wagtail_hooks import PermissionMenuItem

from wagtail.admin.viewsets.model import ModelViewSet
from .models import Banner


from apps.core.audience_forms import AudienceForm

class BannerViewSet(ModelViewSet):
    def get_form_class(self, for_update=False):
        base = super().get_form_class(for_update=for_update)
        return type("BannerAudienceForm", (AudienceForm, base), {})

    model = Banner
    icon = "doc-full"
    add_to_admin_menu = False
    list_display = ["title", "enabled", "position", "starts_at", "ends_at"]
    search_fields = ["title", "body"]
    list_filter = ["enabled"]
    form_fields = ["title", "body", "image", "target_url", "audience_mode", "audience_filters", "audience_ids", "format", "presentation",  "enabled", "position", "starts_at", "ends_at"]


@hooks.register("register_admin_viewset")
def register_content():
    return BannerViewSet("pulse_banners_content")


@hooks.register("register_admin_menu_item")
def module_menu():
    item = PermissionMenuItem("Настройки", reverse("wagtailsettings:edit", args=["banners", "bannerssettings"]), name="banners-settings", icon_name="cog", permissions=("banners.change_bannerssettings",))
    return SubmenuMenuItem("Баннеры", Menu(items=[PermissionMenuItem("Материалы", reverse("pulse_banners_content:index"), name="banners-content", icon_name="doc-full", permissions=("banners.view_banner", "banners.add_banner", "banners.change_banner", "banners.delete_banner")), item]), name="pulse-banners", icon_name="cog", order=205)
