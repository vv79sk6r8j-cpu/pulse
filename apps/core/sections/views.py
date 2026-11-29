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
