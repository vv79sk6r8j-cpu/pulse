from django.http import Http404
from django.shortcuts import render
from django.core.exceptions import ValidationError
from apps.core.sections.models import Section
from apps.core.sections.navigation import navigation_items
from apps.pocus.schema import validate_protocol


def render_protocol(request, revision, material, *, preview=False):
    if preview and not (request.user.has_perm("relations.view_revisionrecord") and request.user.has_perm("pocus.view_protocol")):
        raise Http404
    if (revision.namespace != "pocus" or revision.material_id != material.pk
            or (not preview and (revision.status != "published" or not material.published))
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
    from copy import deepcopy
    from wagtail.images import get_image_model
    protocol = deepcopy(protocol)
    owners = protocol["windows"] + protocol["study"].get("blocks", [])
    figures = [figure for owner in owners for figure in owner.get("media", [])
               if isinstance(figure, dict)]
    ids = {int(figure["image_id"]) for figure in figures
           if str(figure.get("image_id", "")).isascii() and str(figure.get("image_id", "")).isdigit()
           and len(str(figure["image_id"])) <= 9}
    images = get_image_model().objects.in_bulk(ids)
    for figure in figures:
        key = str(figure.get("image_id", ""))
        figure["image"] = images.get(int(key)) if key.isascii() and key.isdigit() and len(key) <= 9 else None
    from apps.relations.public_links import related_materials
    return render(request, "pocus/protocol.html", {
        "related": related_materials("pocus", material) if not preview else [],
        "section": Section.objects.get(key="pocus", enabled=True),
        "navigation": navigation_items(), "material": material,
        "revision": revision, "protocol": protocol, "docx_exports": exports,
    })
