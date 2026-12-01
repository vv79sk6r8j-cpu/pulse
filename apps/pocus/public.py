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
    return render(request, "pocus/protocol.html", {
        "section": Section.objects.get(key="pocus", enabled=True),
        "navigation": navigation_items(), "material": material,
        "revision": revision, "protocol": protocol,
    })
