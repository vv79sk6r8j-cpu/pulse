from django.contrib.auth.decorators import permission_required
from django.shortcuts import get_object_or_404, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET
from .editorial import RevisionRecord
from apps.clinical_content.blocks import TheoryBlocks

@never_cache
@require_GET
@permission_required("relations.view_revisionrecord",raise_exception=True)
def preview_view(request,revision_id):
    from django.core.exceptions import PermissionDenied
    from django.http import Http404
    revision=get_object_or_404(RevisionRecord,pk=revision_id)
    if revision.namespace == "calculators":
        if not request.user.has_perm("calculators.view_calculator"):
            raise PermissionDenied
        from apps.calculators.models import Calculator
        get_object_or_404(Calculator,pk=revision.material_id,legacy_key="qSOFA")
        from django.conf import settings
        response=render(request,"public/react.html",{"page":"qSOFA","section":{"title":"Предпросмотр qSOFA"},"enabled_titles":[],"catalog_data":{},"related":[],"calculator_texts":revision.snapshot.get("calculator_texts",{}),"frontend_ready":(settings.BASE_DIR/"frontend_build"/"pulse.js").is_file(),"preview_revision":revision})
        response["X-Robots-Tag"]="noindex, nofollow"
        return response
    if revision.namespace != "clinical_content":
        raise Http404
    if not request.user.has_perm("clinical_content.view_article"):
        raise PermissionDenied
    snapshot=revision.snapshot
    modes=[mode for mode in ("clinical","study") if snapshot.get(mode+"_enabled",True)]
    mode=request.GET.get("mode","clinical")
    if mode not in modes:
        mode=next(iter(modes),None)
    content=TheoryBlocks(required=False).to_python(snapshot.get(mode,[])) if mode else []
    response=render(request,"relations/preview.html",{"revision":revision,"snapshot":snapshot,"modes":modes,"mode":mode,"content":content,"mobile":request.GET.get("device")=="mobile"})
    response["X-Robots-Tag"]="noindex, nofollow"
    return response
