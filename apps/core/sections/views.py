from django.conf import settings
from django.shortcuts import get_object_or_404, render
from .models import Section
from .navigation import navigation_items

from django.apps import apps
from django.urls import reverse

MATERIAL_MODELS = {"calculators":"Calculator","clinical_content":"Article","documents":"Document","pocus":"Protocol","references":"Reference"}

def catalog_data():
    enabled = set(Section.objects.filter(enabled=True).values_list("key", flat=True))
    from django.db.models import Q
    from apps.relations.editorial import RevisionRecord
    constructor_ids = RevisionRecord.objects.filter(namespace="clinical_content",status="published",snapshot__has_key="clinical_enabled").values("material_id")
    icd_ids = RevisionRecord.objects.filter(namespace="references", status="published", icd10_dataset__import_report__source_rights_verified=True).values("material_id")
    kes_ids = RevisionRecord.objects.filter(namespace="references", status="published", kes_dataset__region__enabled=True, kes_dataset__import_report__source_verified=True, kes_dataset__import_report__source_rights_verified=True).values("material_id")
    pocus_ids = RevisionRecord.objects.filter(namespace="pocus", status="published", snapshot__has_key="protocol").values("material_id")
    document_ids = RevisionRecord.objects.filter(namespace="documents", status="published", snapshot__has_key="pdf").values("material_id")
    legacy = Q(legacy_key__isnull=False) & ~Q(legacy_key="")
    return {key: [
        {"id": m.pk, "namespace": key, "key": (key+"-"+str(m.pk)) if key in ("clinical_content", "pocus") and not m.legacy_key else ("icd-10" if key == "references" and m.slug == "icd-10" else ("kes" if key == "references" and m.slug == "kes" else m.legacy_key)), "title": m.title, "description": m.description,
         "url": reverse("material-" + key, kwargs={"slug": m.slug})}
        for m in apps.get_model(key, model).objects.filter(published=True, visibility='normal', clinical_blocked=False).filter((legacy & ~Q(slug__in=["icd-10", "kes"]) if key == "references" else legacy) | (Q(pk__in=document_ids) if key == "documents" else Q(pk__in=[])) | (Q(pk__in=pocus_ids) if key == "pocus" else Q(pk__in=[])) | (Q(pk__in=constructor_ids) if key == "clinical_content" else ((Q(pk__in=icd_ids, slug="icd-10") | Q(pk__in=kes_ids, slug="kes")) if key == "references" else Q(pk__in=[])))).order_by("position", "id")
    ] for key, model in MATERIAL_MODELS.items() if key in enabled}

def home_features():
    # Missing settings must not create records during a public GET.
    from apps.banners.models import BannersSettings
    from apps.stories.models import StoriesSettings
    from apps.surveys.models import SurveysSettings
    return {
        key: model.objects.filter(enabled=True).exists()
        for key, model in (
            ("banners", BannersSettings),
            ("stories", StoriesSettings),
            ("surveys", SurveysSettings),
        )
    }

def home_communications(request, flags):
    from apps.banners.models import Banner
    from apps.stories.models import Story
    from django.utils.http import url_has_allowed_host_and_scheme
    from django.middleware.csrf import get_token
    result = {'csrf': get_token(request)}
    for key, model in (("banners", Banner), ("stories", Story)):
        result[key] = []
        if not flags.get(key):
            continue
        # Public authentication is not yet released. Never serialize targeted content.
        for item in model.visible().filter(audience_mode="all"):
            if key == "banners" and item.placement != "home":
                continue
            url = item.target_url
            if url and not url_has_allowed_host_and_scheme(url, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
                url = ""
            result[key].append({"id": item.pk, "title": item.title, "body": item.body,
                "image": item.image.url if item.image else "", "url": url,
                "format": getattr(item, "format", "standard"),
                "presentation": getattr(item, "presentation", "builder")})
    if flags.get('surveys'):
        from apps.surveys.views import public_surveys
        from django.middleware.csrf import get_token
        result['surveys'] = public_surveys(request)
        result['csrf'] = get_token(request)
    return result


def section_page(request, key, page=None, related=None, calculator_texts=None, material=None):
    section = get_object_or_404(Section, key=key, enabled=True)
    ready = (settings.BASE_DIR / "frontend_build" / "pulse.js").is_file()
    if key in MATERIAL_MODELS and material is None and page is None:
        return render(request, "public/catalog.html", {"section": section, "navigation": navigation_items(), "catalog_items": catalog_data().get(key, [])})
    flags = home_features() if key == "home" else {}
    data = catalog_data()
    navigation = navigation_items()
    home_cards = [{**item, "count": len(data.get(item["key"], []))} for item in navigation if item["key"] != "home"] if key == "home" else []
    return render(request, "public/home.html" if key == "home" else ("public/react.html" if ready else "public/section.html"), {
        "section": section, "navigation": navigation_items(), "material": material, "section_route": "section-" + key,
        "page": page or Section.Key(key).label,
        "enabled_titles": [Section.Key(s.key).label for s in Section.objects.filter(enabled=True, show_in_navigation=True)],
        "frontend_ready": ready,
        "home_features": flags,
        "home_communications": home_communications(request, flags) if key == "home" else {},
        "catalog_data": data,
        "home_cards": home_cards,
        "related": related or [],
        "calculator_texts": calculator_texts or {},
    })

def material_page(request, key, slug):
    from django.apps import apps
    from django.http import Http404
    models = {"calculators":"Calculator","clinical_content":"Article","documents":"Document","pocus":"Protocol","references":"Reference"}
    from apps.relations.models import SlugHistory
    from django.http import HttpResponsePermanentRedirect
    get_object_or_404(Section, key=key, enabled=True)
    model = apps.get_model(key, models[key])
    material = model.objects.filter(slug=slug, published=True, visibility='normal', clinical_blocked=False).first()
    if getattr(settings, "PULSE_DEV_DRAFTS", False) and request.get_host().split(":")[0] == "dev.pulse-air.ru":
        draft_material = model.objects.filter(slug=slug, visibility="normal", clinical_blocked=False).first()
        if draft_material and request.user.has_perm("relations.view_revisionrecord") and request.GET.get("preview") == "1":
            from apps.relations.editorial import RevisionRecord
            from apps.relations.preview import preview_view
            draft = RevisionRecord.objects.filter(namespace=key, material_id=draft_material.pk).exclude(status__in=["blocked", "archived"]).order_by("-pk").first()
            if draft:
                return preview_view(request, draft.pk)
    if material is None:
        history = get_object_or_404(SlugHistory, namespace=key, slug=slug)
        target = get_object_or_404(model, pk=history.material_id, published=True, visibility='normal', clinical_blocked=False)
        from apps.relations.availability import material_availability
        if target.slug == slug or not material_availability(key,target.pk)["available"]:
            raise Http404
        return HttpResponsePermanentRedirect(reverse("material-" + key, kwargs={"slug": target.slug}))
    if key == "documents":
        from apps.relations.editorial import RevisionRecord
        revision = RevisionRecord.objects.filter(namespace=key, material_id=material.pk, status="published").first()
        if revision and "pdf" in revision.snapshot:
            from apps.documents.revision_pdf import verified_pdf
            from django.http import HttpResponse
            from django.core.exceptions import ValidationError
            try:
                filename, data = verified_pdf(revision.snapshot)
            except ValidationError as exc:
                raise Http404("PDF unavailable") from exc
            if request.GET.get("pdf") != "1":
                from apps.relations.public_links import related_materials
                return render(request, "public/document_detail.html", {"material": material, "section": Section.objects.get(key=key), "navigation": navigation_items(), "related": related_materials(key, material)})
            response = HttpResponse(data, content_type="application/pdf")
            response["Content-Disposition"] = f'inline; filename="{filename}"'
            response["X-Content-Type-Options"] = "nosniff"
            return response
    if key == "clinical_content":
        from apps.relations.editorial import RevisionRecord
        revision = RevisionRecord.objects.filter(namespace=key,material_id=material.pk,status="published").first()
        if revision and "clinical_enabled" in revision.snapshot:
            from apps.clinical_content.public import render_article
            return render_article(request,revision,material)
    if key == "pocus":
        from apps.relations.editorial import RevisionRecord
        revision = RevisionRecord.objects.filter(namespace=key, material_id=material.pk, status="published").first()
        if revision and "protocol" in revision.snapshot:
            from apps.pocus.public import render_protocol
            return render_protocol(request, revision, material)
    if key == "references" and material.slug == "kes":
        from apps.references.views import kes_page
        return kes_page(request, material)
    if key == "references" and material.slug == "icd-10":
        from apps.references.views import icd10_page
        return icd10_page(request, material)
    if not material.legacy_key:
        raise Http404("Material renderer not yet available")
    from apps.relations.public_links import related_materials
    related = related_materials(key, material)
    texts = {}
    if key == "calculators":
        from apps.relations.editorial import RevisionRecord
        revision = RevisionRecord.objects.filter(namespace=key,material_id=material.pk,status="published").first()
        if revision and ("calculator_texts" in revision.snapshot or "calculator_artifact" in revision.snapshot):
            from apps.calculators.public import render_calculator
            return render_calculator(request, revision, material, navigation_items(), related)
    return section_page(request, key, page=material.legacy_key, related=related, calculator_texts=texts, material=material)
