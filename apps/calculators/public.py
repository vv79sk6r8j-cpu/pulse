import base64

from django.core.exceptions import ValidationError
from django.shortcuts import render
from django.utils.html import json_script, format_html
from django.views.decorators.cache import never_cache

from .artifact_storage import read_verified_bundle
from .revision_validation import validate_calculator_revision


@never_cache
def render_calculator(request, revision, material, navigation, related):
    from apps.core.sections.models import Section
    context = {"revision": revision, "material": material, "section": Section.objects.get(key="calculators"),
               "navigation": navigation, "related": related, "embedded": request.GET.get("embed") == "1"}
    context["shell_template"] = "public/calculator_embed.html" if context["embedded"] else "public/base.html"
    try:
        if revision.status != "published" or revision.material_id != material.pk or revision.namespace != "calculators":
            raise ValidationError("Invalid published revision")
        validate_calculator_revision(revision)
        payload = read_verified_bundle(revision)
        encoded = base64.b64encode(payload).decode("ascii")
        texts = json_script(revision.snapshot["calculator_texts"], "pulse-calculator-texts")
        context["frame_document"] = (
            '<!doctype html><html lang="ru"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; script-src data:; style-src \'unsafe-inline\'; connect-src \'none\'; form-action \'none\'; base-uri \'none\'">'
            '</head><body>' + str(texts) +
            str(format_html('<div id="root" data-django="true" data-page="{}"></div>', material.legacy_key)) +
            '<script type="module" src="data:text/javascript;base64,' + encoded + '"></script></body></html>'
        )
    except ValidationError:
        context["unavailable"] = True
        return render(request, "public/calculator_revision.html", context, status=503)
    return render(request, "public/calculator_revision.html", context)
