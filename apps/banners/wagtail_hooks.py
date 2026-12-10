from django.urls import reverse, path
from django.contrib.auth.decorators import permission_required
from django.shortcuts import render, get_object_or_404
from wagtail import hooks
from wagtail.admin.menu import Menu, SubmenuMenuItem
from apps.core.wagtail_hooks import PermissionMenuItem

from apps.core.communication_admin import CommunicationViewSet
from .models import Banner


from apps.core.audience_forms import AudienceForm

class BannerViewSet(CommunicationViewSet):
    def get_form_class(self, for_update=False):
        base = super().get_form_class(for_update=for_update)
        return type("BannerAudienceForm", (AudienceForm, base), {})

    model = Banner
    icon = "doc-full"
    add_to_admin_menu = False
    list_display = ["title", "enabled", "position", "starts_at", "ends_at"]
    search_fields = ["title", "body"]
    list_filter = ["enabled", "audience_mode", "format"]
    form_fields = ["title", "body", "image", "target_url", "audience_mode", "audience_filters", "audience_ids", "format", "presentation",  "enabled", "position", "starts_at", "ends_at"]


@hooks.register("register_admin_viewset")
def register_content():
    return BannerViewSet("pulse_banners_content")


@hooks.register("register_admin_menu_item")
def module_menu():
    item = PermissionMenuItem("Настройки", reverse("wagtailsettings:edit", args=["banners", "bannerssettings"]), name="banners-settings", icon_name="cog", permissions=("banners.change_bannerssettings",))
    return SubmenuMenuItem("Баннеры", Menu(items=[PermissionMenuItem("Материалы", reverse("pulse_banners_content:index"), name="banners-content", icon_name="doc-full", permissions=("banners.view_banner", "banners.add_banner", "banners.change_banner", "banners.delete_banner")), item]), name="pulse-banners", icon_name="cog", order=205)

@permission_required("banners.view_banner", raise_exception=True)
def material_statistics(request, pk):
    material = get_object_or_404(Banner, pk=pk)
    return render(request, "communications/statistics.html", {"material": material, "views": material.events.filter(kind="view").count(), "clicks": material.events.filter(kind="click").count(), "settings_url": reverse("pulse_banners_content:edit", args=[pk]) if request.user.has_perm("banners.change_banner") else None})

@hooks.register("register_admin_urls")
def material_statistics_urls():
    return [path("pulse-banners/<int:pk>/statistics/", material_statistics, name="pulse-banners-material-statistics")]
