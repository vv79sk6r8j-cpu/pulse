import re
import unicodedata
from django.apps import apps
from django.urls import reverse
from django.utils.html import strip_tags
from apps.core.sections.models import Section
from apps.relations.availability import MODELS, material_availability
from apps.relations.editorial import RevisionRecord


def normalize(value):
    return " ".join(unicodedata.normalize("NFKC", strip_tags(str(value))).casefold().replace("ё", "е").split())


def text_values(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from text_values(item)
    elif isinstance(value, dict):
        for key, item in value.items():
            if key not in {"id", "url", "image", "source", "license", "type", "material_id", "namespace"}:
                yield from text_values(item)


def search_materials(query, namespace=""):
    query = normalize(query[:200])
    tokens = re.findall(r"\w+", query)
    if not tokens or (namespace and namespace not in MODELS):
        return []
    enabled = set(Section.objects.filter(enabled=True).values_list("key", flat=True))
    results = []
    for key, name in MODELS.items():
        if key not in enabled or (namespace and key != namespace):
            continue
        materials = apps.get_model(key, name).objects.filter(published=True, visibility="normal", clinical_blocked=False)
        revisions = dict(RevisionRecord.objects.filter(namespace=key, status="published").values_list("material_id", "snapshot"))
        for material in materials:
            snapshot = revisions.get(material.pk, {})
            title = normalize(material.title)
            metadata = normalize(" ".join(text_values([material.description, material.slug, material.legacy_key or "", snapshot.get("tags", []), snapshot.get("categories", []), snapshot.get("search_keywords", [])])))
            body = normalize(" ".join(text_values([snapshot.get(mode, []) for mode in ("clinical", "study") if snapshot.get(mode + "_enabled")]))) if key == "clinical_content" else ""
            if not all(token in title or token in metadata or token in body for token in tokens):
                continue
            if key == "references" and material.slug == "icd-10":
                from apps.references.models import ICD10Dataset
                if not ICD10Dataset.objects.filter(revision__namespace=key, revision__material_id=material.pk, revision__status="published", import_report__source_rights_verified=True).exists():
                    continue
            elif not material_availability(key, material.pk)["available"]:
                continue
            score = (100 if title == query else 50 if query in title else 0) + sum(10 if token in title else 5 if token in metadata else 1 for token in tokens)
            results.append(dict(title=material.title, description=material.description, namespace=key, section=Section.Key(key).label, url=reverse("material-" + key, kwargs={"slug": material.slug}), score=score))
    return sorted(results, key=lambda item: (-item["score"], normalize(item["title"]), item["url"]))[:100]
