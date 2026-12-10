from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet
from apps.relations.twix_columns import MaterialColumns
from wagtail.admin.panels import FieldPanel
from django.urls import reverse
from django.utils.html import format_html
from .models import Article

class MaterialViewSet(MaterialColumns, SnippetViewSet):
    model = Article
    panels = [FieldPanel("slug"), FieldPanel("position")]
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
