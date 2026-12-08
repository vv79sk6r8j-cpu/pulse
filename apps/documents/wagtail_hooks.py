from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet
from apps.relations.twix_columns import MaterialColumns
from wagtail.admin.panels import FieldPanel
from django.urls import reverse
from django.utils.html import format_html
from .models import Document

class MaterialViewSet(MaterialColumns, SnippetViewSet):
    model = Document
    panels = [FieldPanel("slug"), FieldPanel("position")]
    list_display = MaterialColumns.list_display

register_snippet(MaterialViewSet)
