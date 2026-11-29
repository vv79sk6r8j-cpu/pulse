from django.urls import reverse
from .models import Section

def navigation_items():
    return [{"key": s.key, "title": s.title, "description": s.description,
             "url": reverse("section-"+s.key), "icon": s.icon}
            for s in Section.objects.filter(enabled=True, show_in_navigation=True)]
