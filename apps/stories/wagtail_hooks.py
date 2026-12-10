from django.urls import reverse, path
from django.contrib.auth.decorators import permission_required
from django.shortcuts import render, get_object_or_404
from wagtail import hooks
from wagtail.admin.menu import Menu, SubmenuMenuItem
from apps.core.wagtail_hooks import PermissionMenuItem

from apps.core.communication_admin import CommunicationViewSet
from .models import Story


from apps.core.audience_forms import AudienceForm

class StoryViewSet(CommunicationViewSet):
    def get_form_class(self, for_update=False):
        base = super().get_form_class(for_update=for_update)
        return type("StoryAudienceForm", (AudienceForm, base), {})

    model = Story
    icon = "doc-full"
    add_to_admin_menu = False
    list_display = ["title", "enabled", "position", "starts_at", "ends_at"]
    search_fields = ["title", "body"]
    list_filter = ["enabled", "audience_mode"]
    form_fields = ["title", "body", "image", "target_url", "audience_mode", "audience_filters", "audience_ids",  "enabled", "position", "starts_at", "ends_at"]


@hooks.register("register_admin_viewset")
def register_content():
    return StoryViewSet("pulse_stories_content")


@hooks.register("register_admin_menu_item")
def module_menu():
    item = PermissionMenuItem("Настройки", reverse("wagtailsettings:edit", args=["stories", "storiessettings"]), name="stories-settings", icon_name="cog", permissions=("stories.change_storiessettings",))
    return SubmenuMenuItem("Stories", Menu(items=[PermissionMenuItem("Материалы", reverse("pulse_stories_content:index"), name="stories-content", icon_name="doc-full", permissions=("stories.view_story", "stories.add_story", "stories.change_story", "stories.delete_story")), item]), name="pulse-stories", icon_name="cog", order=206)

@permission_required("stories.view_story", raise_exception=True)
def material_statistics(request, pk):
    material = get_object_or_404(Story, pk=pk)
    return render(request, "communications/statistics.html", {"material": material, "views": material.events.filter(kind="view").count(), "clicks": material.events.filter(kind="click").count(), "settings_url": reverse("pulse_stories_content:edit", args=[pk]) if request.user.has_perm("stories.change_story") else None})

@hooks.register("register_admin_urls")
def material_statistics_urls():
    return [path("pulse-stories/<int:pk>/statistics/", material_statistics, name="pulse-stories-material-statistics")]
