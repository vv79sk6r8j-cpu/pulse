from django.apps import apps
from django.db.models import Q
from django.http import JsonResponse
from django.urls import reverse
from django.views.decorators.http import require_GET
from .availability import MODELS, material_availability

PREFIXES = {"clinical_content":"theory","calculators":"calculators","documents":"documents","pocus":"pocus","references":"references"}

@require_GET
def material_search(request):
    if not request.user.has_perm("relations.view_revisionrecord"):
        return JsonResponse({"error":"Forbidden"}, status=403)
    query = request.GET.get("q","").strip()[:200]
    namespace = request.GET.get("namespace","")
    term = query.split("?")[0].rstrip("/").rsplit("/",1)[-1]
    results = []
    for key, name in MODELS.items():
        if namespace and namespace != key:
            continue
        if not request.user.has_perm(f"{key}.view_{name.lower()}"):
            continue
        model = apps.get_model(key,name)
        match = Q(title__icontains=query) | Q(slug__icontains=term)
        if term.isdecimal() and len(term)<10:
            match |= Q(pk=int(term))
        if request.GET.get("exact_id") == "1":
            if not term.isdecimal() or len(term)>=10:
                continue
            match = Q(pk=int(term))
        for item in model.objects.filter(match).order_by("title","pk")[:20]:
            availability = material_availability(key,item.pk)
            results.append({"admin_url":reverse("pulse_material_card",args=[key,item.pk]),"namespace":key,"id":item.pk,"title":item.title,"slug":item.slug,"url":f"/{PREFIXES[key]}/{item.slug}/","status":str(item.effective_status),"available":availability["available"]})
    return JsonResponse({"results":results[:100]})
