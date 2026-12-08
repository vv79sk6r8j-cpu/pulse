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
    if revision.namespace in ("pocus", "references"):
        from django.apps import apps
        model = apps.get_model(revision.namespace, "Protocol" if revision.namespace == "pocus" else "Reference")
        material = get_object_or_404(model, pk=revision.material_id)
        if revision.namespace == "pocus":
            from apps.pocus.public import render_protocol
            response = render_protocol(request, revision, material, preview=True)
        elif material.slug == "kes":
            from apps.references.views import kes_page
            response = kes_page(request, material, preview_revision=revision)
        elif material.slug == "icd-10":
            from apps.references.views import icd10_page
            response = icd10_page(request, material, preview_revision=revision)
        else:
            raise Http404
        response["X-Robots-Tag"] = "noindex, nofollow"
        return response
    if revision.namespace == "documents":
        if not request.user.has_perm("documents.view_document"):
            raise PermissionDenied
        from apps.documents.revision_pdf import verified_pdf
        from django.core.exceptions import ValidationError
        from django.http import HttpResponse
        try:
            filename, data = verified_pdf(revision.snapshot)
        except ValidationError as exc:
            raise Http404("PDF unavailable") from exc
        response = HttpResponse(data, content_type="application/pdf")
        response["Content-Disposition"] = f'inline; filename="{filename}"'
        response["X-Robots-Tag"] = "noindex, nofollow"
        response["X-Content-Type-Options"] = "nosniff"
        return response
    if revision.namespace == "calculators":
        if not request.user.has_perm("calculators.view_calculator"):
            raise PermissionDenied
        from apps.calculators.models import Calculator
        from apps.calculators.scale_registry import VERSIONED_KEYS
        calculator = get_object_or_404(Calculator,pk=revision.material_id,legacy_key__in=VERSIONED_KEYS)
        from django.core.exceptions import ValidationError
        from apps.calculators.artifact_storage import read_verified_bundle
        from apps.calculators.artifacts import resolve_revision_artifact
        from django.utils.html import json_script
        import base64
        context = {"revision": revision}
        try:
            payload = read_verified_bundle(revision)
            artifact = resolve_revision_artifact(revision)
            encoded = base64.b64encode(payload).decode("ascii")
            texts = json_script(revision.snapshot.get("calculator_texts", {}), "pulse-calculator-texts")
            context["git_commit"] = artifact.git_commit
            context["frame_document"] = (
                '<!doctype html><html lang="ru"><head><meta charset="utf-8">'
                '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; script-src data:; style-src \'unsafe-inline\'; connect-src \'none\'; form-action \'none\'; base-uri \'none\'">'
                '</head><body>' + str(texts) +
                '<div id="root" data-django="true" data-page="' + calculator.legacy_key + '"></div>' +
                '<script type="module" src="data:text/javascript;base64,' + encoded + '"></script></body></html>'
            )
        except ValidationError as exc:
            context["error"] = "; ".join(exc.messages)
        response = render(request, "relations/calculator_preview.html", context)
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
