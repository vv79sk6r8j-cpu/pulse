from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet
from wagtail.admin.panels import FieldPanel
from .models import Reference

class MaterialViewSet(SnippetViewSet):
    model = Reference
    panels = [FieldPanel("slug"), FieldPanel("position")]
    list_display = ["title", "slug", "effective_status"]

register_snippet(MaterialViewSet)
