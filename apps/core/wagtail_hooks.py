from wagtail import hooks
from wagtail.admin.viewsets.model import ModelViewSet
from .models import Section
class SectionViewSet(ModelViewSet):
    model = Section
    icon = "list-ul"
    add_to_admin_menu = True
    menu_label = "Разделы платформы"
    list_display = ["title", "key", "enabled", "show_in_navigation", "position"]
    form_fields = ["key", "title", "description", "icon", "position", "enabled", "show_in_navigation"]
@hooks.register("register_admin_viewset")
def register_sections():
    return SectionViewSet("pulse_sections")
