from django.http import JsonResponse, Http404
from django.db.models import Q, Case, When, Value, IntegerField, TextField
from django.db.models.functions import Cast
from django.views.decorators.http import require_GET
from apps.relations.editorial import RevisionRecord
from .models import Reference, ICD10Dataset
from .icd10 import normalize_code


def published_dataset(request=None):
    if request is not None and request.GET.get("revision"):
        if not (request.user.has_perm("relations.view_revisionrecord") and request.user.has_perm("references.view_reference")):
            raise Http404
        dataset = ICD10Dataset.objects.filter(revision_id=request.GET["revision"], revision__namespace="references").first()
        if not dataset:
            raise Http404
        return dataset
    from apps.core.sections.models import Section
    if not Section.objects.filter(key="references", enabled=True).exists():
        raise Http404
    material = Reference.objects.filter(slug="icd-10", published=True,
        visibility="normal", clinical_blocked=False).first()
    if not material:
        raise Http404
    dataset = ICD10Dataset.objects.filter(revision__namespace="references",
        revision__material_id=material.pk,
        revision__status=RevisionRecord.Status.PUBLISHED,
        import_report__source_rights_verified=True, nodes__isnull=False).distinct().first()
    if not dataset:
        raise Http404
    return dataset


CHAPTER_RANGES = dict(zip(
    ('I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX', 'XXI', 'XXII'),
    ('A00–B99', 'C00–D48', 'D50–D89', 'E00–E90', 'F00–F99', 'G00–G99', 'H00–H59', 'H60–H95', 'I00–I99', 'J00–J99', 'K00–K93', 'L00–L99', 'M00–M99', 'N00–N99', 'O00–O99', 'P00–P96', 'Q00–Q99', 'R00–R99', 'S00–T98', 'V01–Y98', 'Z00–Z99', 'U00–U99'),
))


def serialize_node(node):
    code = CHAPTER_RANGES.get(node.code.strip().upper(), node.code) if node.kind == 'chapter' else node.code
    return {"key": node.identity.key, "code": code, "source_code": node.code, "title": node.title,
            "kind": node.kind, "is_leaf": node.is_leaf, "is_codable": node.is_codable}


@require_GET
def icd10_nodes(request):
    dataset = published_dataset(request)
    nodes = dataset.nodes.select_related("identity")
    query = request.GET.get("q", "").strip()[:150]
    parent = request.GET.get("parent", "")[:150]
    if query:
        code = normalize_code(query)
        nodes = nodes.alias(synonym_text=Cast("synonyms", output_field=TextField()))
        matches = Q(title__icontains=query) | Q(synonym_text__icontains=query)
        if code:
            matches |= Q(normalized_code__startswith=code)
        nodes = nodes.filter(matches)
        nodes = nodes.annotate(rank=Case(
            When(Q(normalized_code=code) & ~Q(normalized_code=""), then=Value(0)),
            When(is_codable=True, then=Value(1)),
            default=Value(2), output_field=IntegerField())).order_by("rank", "position", "pk")
    elif parent:
        nodes = nodes.filter(parent__identity__key=parent)
    else:
        nodes = nodes.filter(parent__isnull=True)
    try:
        offset = max(0, min(int(request.GET.get("offset", "0")), 100000))
    except ValueError:
        offset = 0
    results = list(nodes[offset:offset+101])
    return JsonResponse({"version": dataset.revision.version,
        "results": [serialize_node(node) for node in results[:100]],
        "next_offset": offset+100 if len(results)>100 else None})


@require_GET
def icd10_detail(request):
    dataset = published_dataset(request)
    node = dataset.nodes.select_related("identity", "parent__identity").filter(
        identity__key=request.GET.get("key", "")[:150]).first()
    if not node:
        raise Http404
    data = serialize_node(node)
    data.update(notes=node.notes, inclusions=node.inclusions, exclusions=node.exclusions,
        cross_references=node.cross_references, parent=node.parent.identity.key if node.parent_id else None)
    ancestors = []
    current = node.parent
    while current is not None:
        ancestors.append(serialize_node(current))
        current = current.parent
    data['ancestors'] = list(reversed(ancestors))
    data['children'] = [serialize_node(child) for child in dataset.nodes.filter(parent=node).select_related('identity')]
    return JsonResponse(data)


def icd10_page(request, material, *, preview_revision=None):
    from django.shortcuts import render
    from apps.core.sections.models import Section
    from apps.core.sections.navigation import navigation_items
    from apps.relations.public_links import related_materials
    dataset = published_dataset(request) if preview_revision is None else ICD10Dataset.objects.filter(revision=preview_revision).first()
    if preview_revision is not None and (not request.user.has_perm("references.view_reference") or not request.user.has_perm("relations.view_revisionrecord") or not dataset):
        raise Http404
    return render(request, "references/icd10.html", {"material": material, "related": related_materials("references", material) if not preview_revision else [],
        "section": Section.objects.get(key="references"), "navigation": navigation_items(),
        "dataset": dataset, "preview_revision": preview_revision})


def kes_page(request, material, *, preview_revision=None):
    from django.shortcuts import render
    from apps.core.sections.models import Section
    from apps.core.sections.navigation import navigation_items
    from .models import KESDataset
    datasets = KESDataset.objects.filter(
        revision__namespace="references", revision__material_id=material.pk,
        revision__status=RevisionRecord.Status.PUBLISHED, region__enabled=True,
        import_report__source_verified=True, import_report__source_rights_verified=True
    ).select_related("region", "revision").order_by("region__title")
    if preview_revision is not None:
        if not (request.user.has_perm("relations.view_revisionrecord") and request.user.has_perm("references.view_reference")) or preview_revision.namespace != "references" or preview_revision.material_id != material.pk:
            raise Http404
        datasets = KESDataset.objects.filter(revision=preview_revision)
    dataset = datasets.first()
    if not dataset:
        raise Http404
    profile = request.GET.get("profile", "anesthesia")
    age = request.GET.get("age", "adult")
    if profile not in ("anesthesia", "intensive_care"):
        profile = "anesthesia"
    if age not in ("adult", "child"):
        age = "adult"
    query = request.GET.get("q", "").strip()[:150]
    groups = kes_groups(dataset, profile, age, query)
    return render(request, "references/kes.html", {
        "related": related_materials("references", material) if not preview_revision else [],
        "material": material, "section": Section.objects.get(key="references", enabled=True),
        "navigation": navigation_items(), "dataset": dataset, "groups": groups,
        "profile": profile, "age": age, "query": query, "preview_revision": preview_revision,
    })


def kes_groups(dataset, profile, age, query):
    normalized = normalize_code(query)
    groups = []
    for group in dataset.groups.prefetch_related("entries"):
        if not query and (group.profile != profile or group.age_group != age):
            continue
        entries = [entry for entry in group.entries.all() if not query or
                   (normalized and normalized in entry.normalized_code) or query.casefold() in entry.title.casefold() or
                   any(normalized and normalized in normalize_code(code) for code in entry.nomenclature_codes)]
        if entries:
            groups.append((group, entries))
    return groups
