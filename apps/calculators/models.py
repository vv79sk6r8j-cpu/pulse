from apps.relations.base import Material

class Calculator(Material):
    def material_card_link(self):
        from django.urls import reverse
        from django.utils.html import format_html
        return format_html('<a href="{}">Карточка материала</a>', reverse("pulse_material_card",args=[self._meta.app_label,self.pk]))
    material_card_link.short_description = "Редакции"
