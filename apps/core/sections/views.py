from django.conf import settings
from django.shortcuts import get_object_or_404, render
from .models import Section
from .navigation import navigation_items

def section_page(request, key, page=None):
    section = get_object_or_404(Section, key=key, enabled=True)
    ready = (settings.BASE_DIR / "frontend_build" / "pulse.js").is_file()
    return render(request, "public/react.html" if ready else "public/section.html", {
        "section": section, "navigation": navigation_items(),
        "page": page or Section.Key(key).label,
        "enabled_titles": [Section.Key(s.key).label for s in Section.objects.filter(enabled=True, show_in_navigation=True)],
        "frontend_ready": ready,
    })

def material_page(request, key, slug):
    from django.apps import apps
    from django.http import Http404
    models = {"calculators":"Calculator","clinical_content":"Article","documents":"Document","pocus":"Protocol","references":"Reference"}
    material = get_object_or_404(apps.get_model(key, models[key]), slug=slug, published=True)
    if not material.legacy_key:
        raise Http404("Material renderer not yet available")
    return section_page(request, key, page=material.legacy_key)
