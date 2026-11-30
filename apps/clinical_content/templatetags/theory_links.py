from django import template
from django.apps import apps
from apps.relations.availability import MODELS, material_availability
from apps.relations.chooser import PREFIXES

register = template.Library()

@register.simple_tag
def theory_link(value):
    namespace = value.get("namespace")
    pk = value.get("material_id")
    if namespace not in MODELS or not material_availability(namespace,pk)["available"]:
        return ""
    item = apps.get_model(namespace,MODELS[namespace]).objects.filter(pk=pk).first()
    return f"/{PREFIXES[namespace]}/{item.slug}/" if item else ""
