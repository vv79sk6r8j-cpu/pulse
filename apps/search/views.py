from django.shortcuts import render
from django.views.decorators.http import require_GET
from apps.core.sections.models import Section
from apps.core.sections.navigation import navigation_items
from apps.relations.availability import MODELS
from .service import search_materials


@require_GET
def search_page(request):
    query = request.GET.get("q", "").strip()[:200]
    namespace = request.GET.get("section", "")
    sections = Section.objects.filter(enabled=True, key__in=MODELS)
    if namespace not in {section.key for section in sections}:
        namespace = ""
    return render(request, "public/search.html", {
        "navigation": navigation_items(),
        "section": {"key": "search", "title": "Поиск"},
        "query": query,
        "selected_section": namespace,
        "search_sections": sections,
        "results": search_materials(query, namespace) if query else [],
    })
