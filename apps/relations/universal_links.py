from django.apps import apps
from django.db.models import Q
from django.urls import reverse
from .availability import MODELS, material_availability
from .models import MaterialLink


def related_materials(namespace, material):
    if namespace not in MODELS or not material_availability(namespace, material.pk)["available"]:
        return []
    endpoint = (namespace, material.pk)
    links = MaterialLink.objects.filter(visible=True).filter(
        Q(source_namespace=namespace, source_id=material.pk) |
        Q(target_namespace=namespace, target_id=material.pk))
    result = []
    for link in links:
        forward = (link.source_namespace, link.source_id) == endpoint
        target_namespace, target_id = ((link.target_namespace, link.target_id) if forward else (link.source_namespace, link.source_id))
        if target_namespace not in MODELS:
            continue
        target = apps.get_model(target_namespace, MODELS[target_namespace]).objects.filter(pk=target_id).first()
        if target and material_availability(target_namespace, target.pk)["available"]:
            result.append({"title": target.title, "description": link.source_description if forward else link.target_description,
                           "url": reverse("material-" + target_namespace, kwargs={"slug": target.slug})})
    return result
