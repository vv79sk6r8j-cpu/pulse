from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet
from apps.relations.twix_columns import MaterialColumns
from wagtail.admin.panels import FieldPanel
from wagtail.admin.views.generic.models import CreateView
from django.shortcuts import redirect


class ArticleCreateView(CreateView):
    def get(self, request, *args, **kwargs):
        return redirect(reverse('pulse_material_create') + '?namespace=clinical_content')

    def post(self, request, *args, **kwargs):
        return self.get(request, *args, **kwargs)

from django.urls import reverse
from django.utils.html import format_html
from .models import Article

class MaterialViewSet(MaterialColumns, SnippetViewSet):
    model = Article
    panels = [FieldPanel("slug"), FieldPanel("position")]
    add_view_class = ArticleCreateView
    search_backend_name = None
    search_fields = ["title", "slug", "description"]
    list_display = MaterialColumns.list_display

register_snippet(MaterialViewSet)


from wagtail import hooks
from wagtail.rich_text import LinkHandler
from django.apps import apps
from apps.relations.availability import MODELS, material_availability


class PulseMaterialLinkHandler(LinkHandler):
    identifier = "pulse-material"

    @classmethod
    def expand_db_attributes(cls, attrs):
        namespace = attrs.get("namespace", "")
        try:
            pk = int(attrs.get("id", ""))
        except (ValueError, TypeError):
            return "<a>"
        if namespace not in MODELS or not material_availability(namespace, pk)["available"]:
            return "<a>"
        material = apps.get_model(namespace, MODELS[namespace]).objects.filter(pk=pk).first()
        if not material:
            return "<a>"
        return format_html('<a href="{}">', reverse("material-" + namespace, kwargs={"slug": material.slug}))


@hooks.register("register_rich_text_features")
def register_pulse_material_links(features):
    features.register_link_type(PulseMaterialLinkHandler)

    from wagtail.admin.rich_text.editors.draftail import features as draftail_features
    from wagtail.admin.rich_text.converters.html_to_contentstate import InlineEntityElementHandler
    from draftjs_exporter.dom import DOM

    class MaterialEntityHandler(InlineEntityElementHandler):
        mutability = "MUTABLE"

        def get_attribute_data(self, attrs):
            return {"namespace": attrs.get("namespace"), "id": attrs.get("id")}

    def entity_decorator(props):
        return DOM.create_element("a", {"linktype": "pulse-material", "namespace": props["namespace"], "id": props["id"]}, props["children"])

    features.register_editor_plugin("draftail", "pulse-material", draftail_features.EntityFeature(
        {"type": "PULSE_MATERIAL", "label": "PULSE", "description": "Ссылка на материал PULSE"},
        js=["clinical_content/material-entity.js"],
    ))
    features.register_converter_rule("contentstate", "pulse-material", {
        "from_database_format": {'a[linktype="pulse-material"]': MaterialEntityHandler("PULSE_MATERIAL")},
        "to_database_format": {"entity_decorators": {"PULSE_MATERIAL": entity_decorator}},
    })
    features.default_features.append("pulse-material")
