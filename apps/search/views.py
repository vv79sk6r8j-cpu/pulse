from django.http import JsonResponse
from django.views.decorators.http import require_GET
from .service import search_materials


@require_GET
def search_page(request):
    query = request.GET.get("q", "").strip()[:200]
    namespace = request.GET.get("section", "")
    return JsonResponse({"results": search_materials(query, namespace) if query else []})
