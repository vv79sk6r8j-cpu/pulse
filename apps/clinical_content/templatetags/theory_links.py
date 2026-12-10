from django import template
from django.apps import apps
from apps.relations.availability import MODELS, material_availability
from django.urls import reverse

register = template.Library()

@register.simple_tag
def theory_link(value):
    namespace = value.get("namespace")
    pk = value.get("material_id")
    if namespace not in MODELS or not material_availability(namespace,pk)["available"]:
        return ""
    item = apps.get_model(namespace,MODELS[namespace]).objects.filter(pk=pk).first()
    return reverse("material-"+namespace, kwargs={"slug":item.slug}) if item else ""


@register.simple_tag
def calculator_embed(value):
    if value.get("namespace") != "calculators":
        return ""
    url = theory_link(value)
    if not url:
        return ""
    from apps.relations.editorial import RevisionRecord
    revision = RevisionRecord.objects.filter(namespace="calculators", material_id=value.get("material_id"), status="published").first()
    if not revision or "calculator_artifact" not in revision.snapshot:
        return ""
    return url + "?embed=1"
