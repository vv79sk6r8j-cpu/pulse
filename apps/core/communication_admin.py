from django.urls import reverse
from django.forms import modelform_factory
from .audience_forms import AudienceForm
from wagtail.admin.views.generic.models import EditView
from wagtail.admin.ui.tables import Column
from django.utils.html import format_html
from wagtail.admin.viewsets.model import ModelViewSet


class CommunicationEditView(EditView):
    template_name = "communications/edit.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        obj = self.object
        app = obj._meta.app_label
        permission = "surveys.view_surveyresponse" if app == "surveys" else f"{app}.view_{obj._meta.model_name}"
        if self.request.user.has_perm(permission):
            context["statistics_url"] = reverse(f"pulse-{app}-material-statistics", args=[obj.pk])
        context["preview_material"] = obj
        context["preview_kind"] = app
        return context


class CommunicationViewSet(ModelViewSet):
    edit_view_class = CommunicationEditView

    def get_list_display(self):
        return [*super().get_list_display(), Column("statistics", label="Статистика", accessor=lambda obj: format_html('<a href="{}">Статистика</a>', reverse(f"pulse-{obj._meta.app_label}-material-statistics", args=[obj.pk])))]

    def get_form_class(self, for_update=False):
        return modelform_factory(self.model, form=AudienceForm, fields=self.form_fields)
