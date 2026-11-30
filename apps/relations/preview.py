from django.contrib.auth.decorators import permission_required
from django.shortcuts import get_object_or_404, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET
from .editorial import RevisionRecord
from apps.clinical_content.blocks import TheoryBlocks

@never_cache
@require_GET
@permission_required(("relations.view_revisionrecord","clinical_content.view_article"),raise_exception=True)
def preview_view(request,revision_id):
    revision=get_object_or_404(RevisionRecord,pk=revision_id,namespace="clinical_content")
    snapshot=revision.snapshot
    modes=[mode for mode in ("clinical","study") if snapshot.get(mode+"_enabled",True)]
    mode=request.GET.get("mode","clinical")
    if mode not in modes:
        mode=next(iter(modes),None)
    content=TheoryBlocks(required=False).to_python(snapshot.get(mode,[])) if mode else []
    response=render(request,"relations/preview.html",{"revision":revision,"snapshot":snapshot,"modes":modes,"mode":mode,"content":content,"mobile":request.GET.get("device")=="mobile"})
    response["X-Robots-Tag"]="noindex, nofollow"
    return response
