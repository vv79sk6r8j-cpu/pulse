from django.shortcuts import get_object_or_404, render
from .models import Section
from .navigation import navigation_items

def section_page(request, key):
    section = get_object_or_404(Section, key=key, enabled=True)
    return render(request, "public/section.html", {
        "section": section, "navigation": navigation_items(),
    })
