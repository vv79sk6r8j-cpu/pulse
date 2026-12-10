from django.urls import reverse
from wagtail import hooks
from wagtail.admin.menu import Menu, SubmenuMenuItem
from apps.core.wagtail_hooks import PermissionMenuItem

from wagtail.admin.viewsets.model import ModelViewSet
from .models import Survey

from apps.core.audience_forms import AudienceForm

class SurveyViewSet(ModelViewSet):
    def get_form_class(self, for_update=False):
        base = super().get_form_class(for_update=for_update)
        return type("SurveyAudienceForm", (AudienceForm, base), {})

    model = Survey
    add_to_admin_menu = False
    list_display = ["title", "enabled", "placement", "position"]
    search_fields = ["title", "question"]
    form_fields = ["title","question","options","enabled","position","starts_at","ends_at","placement","delay_seconds","audience_mode","audience_filters","audience_ids"]

@hooks.register("register_admin_viewset")
def register_surveys():
    return SurveyViewSet("pulse_surveys_content")

@hooks.register("register_admin_menu_item")
def module_menu():
    item = PermissionMenuItem("Настройки", reverse("wagtailsettings:edit", args=["surveys", "surveyssettings"]), name="surveys-settings", icon_name="cog", permissions=("surveys.change_surveyssettings",))
    return SubmenuMenuItem("Опросы", Menu(items=[PermissionMenuItem("Материалы", reverse("pulse_surveys_content:index"), name="surveys-content", icon_name="doc-full", permissions=("surveys.view_survey","surveys.add_survey","surveys.change_survey","surveys.delete_survey")), item]), name="pulse-surveys", icon_name="cog", order=207)
