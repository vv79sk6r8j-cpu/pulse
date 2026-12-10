from django.urls import reverse
from .availability import material_availability


def related_materials(namespace, material):
    if namespace == "clinical_content":
        links = material.calculator_links.filter(visible=True).select_related("calculator")
        target_namespace, field = "calculators", "calculator"
    elif namespace == "calculators":
        links = material.article_links.filter(visible=True).select_related("article")
        target_namespace, field = "clinical_content", "article"
    else:
        return []
    if not material_availability(namespace, material.pk)["available"]:
        return []
    result = []
    for link in links:
        target = getattr(link, field)
        if material_availability(target_namespace, target.pk)["available"]:
            result.append({"title": target.title, "description": link.description,
                           "url": reverse("material-" + target_namespace, kwargs={"slug": target.slug})})
    return result
