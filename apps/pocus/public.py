from django.http import Http404
from django.shortcuts import render
from django.core.exceptions import ValidationError
from apps.core.sections.models import Section
from apps.core.sections.navigation import navigation_items
from apps.pocus.schema import validate_protocol


def render_protocol(request, revision, material):
    if (revision.namespace != "pocus" or revision.material_id != material.pk
            or revision.status != "published" or not material.published
            or material.visibility != "normal" or material.clinical_blocked):
        raise Http404
    try:
        protocol = validate_protocol(revision.snapshot.get("protocol"))
    except ValidationError as exc:
        raise Http404 from exc
    import base64, io, zipfile
    from apps.pocus.docx_templates import variable_report
    templates = revision.snapshot.get("pocus_templates", {})
    exports = {}
    for key in ("filled_docx", "blank_docx"):
        template = templates.get(key)
        if not template:
            continue
        if key == "filled_docx":
            report = variable_report(template, protocol)
            if report["missing"] or report["unknown"] or report["malformed"]:
                continue
        with zipfile.ZipFile(io.BytesIO(base64.b64decode(template["data"]))) as archive:
            exports[key] = [[name, base64.b64encode(archive.read(name)).decode("ascii")] for name in archive.namelist()]
    return render(request, "pocus/protocol.html", {
        "section": Section.objects.get(key="pocus", enabled=True),
        "navigation": navigation_items(), "material": material,
        "revision": revision, "protocol": protocol, "docx_exports": exports,
    })
