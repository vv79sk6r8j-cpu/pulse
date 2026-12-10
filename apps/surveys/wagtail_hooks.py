from django.urls import reverse, path
from django.contrib.auth.decorators import permission_required
from django.shortcuts import render, get_object_or_404
from django.db.models import Count
from .models import SurveyResponse
from wagtail import hooks
from wagtail.admin.menu import Menu, SubmenuMenuItem
from apps.core.wagtail_hooks import PermissionMenuItem

from apps.core.communication_admin import CommunicationViewSet
from .models import Survey

from apps.core.audience_forms import AudienceForm

class SurveyViewSet(CommunicationViewSet):
    def get_form_class(self, for_update=False):
        base = super().get_form_class(for_update=for_update)
        return type("SurveyAudienceForm", (AudienceForm, base), {})

    model = Survey
    add_to_admin_menu = False
    list_display = ["title", "enabled", "placement", "position"]
    search_fields = ["title", "question"]
    list_filter = ["enabled", "placement", "audience_mode"]
    form_fields = ["title","question","options","enabled","position","starts_at","ends_at","placement","delay_seconds","repeat_hours","audience_mode","audience_filters","audience_ids"]

@hooks.register("register_admin_viewset")
def register_surveys():
    return SurveyViewSet("pulse_surveys_content")

@permission_required("surveys.view_surveyresponse", raise_exception=True)
@permission_required("surveys.view_survey", raise_exception=True)
def survey_statistics(request, pk):
    survey = get_object_or_404(Survey.objects.annotate(total=Count("responses")), pk=pk)
    rows = list(SurveyResponse.objects.filter(survey=survey).values("answer").annotate(count=Count("pk")).order_by("answer"))
    return render(request, "surveys/statistics.html", {"results": [{"survey": survey, "answers": rows}], "material": survey, "settings_url": reverse("pulse_surveys_content:edit", args=[pk]) if request.user.has_perm("surveys.change_survey") else None})

@hooks.register("register_admin_urls")
def survey_statistics_urls():
    return [path("pulse-surveys/<int:pk>/statistics/", survey_statistics, name="pulse-surveys-material-statistics")]

@hooks.register("register_admin_menu_item")
def module_menu():
    item = PermissionMenuItem("Настройки", reverse("wagtailsettings:edit", args=["surveys", "surveyssettings"]), name="surveys-settings", icon_name="cog", permissions=("surveys.change_surveyssettings",))
    return SubmenuMenuItem("Опросы", Menu(items=[PermissionMenuItem("Материалы", reverse("pulse_surveys_content:index"), name="surveys-content", icon_name="doc-full", permissions=("surveys.view_survey","surveys.add_survey","surveys.change_survey","surveys.delete_survey")), item]), name="pulse-surveys", icon_name="cog", order=207)
