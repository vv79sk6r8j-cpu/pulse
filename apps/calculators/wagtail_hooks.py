from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet
from wagtail.admin.panels import FieldPanel
from django.urls import reverse
from django.utils.html import format_html
from .models import Calculator

class MaterialViewSet(SnippetViewSet):
    model = Calculator
    panels = [FieldPanel("slug"), FieldPanel("position")]
    list_display = ["id", "title", "slug", "effective_status", "material_card_link"]

register_snippet(MaterialViewSet)
