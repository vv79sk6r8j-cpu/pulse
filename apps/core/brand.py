from django.db import models
from wagtail.admin.panels import FieldPanel
from wagtail.contrib.settings.models import BaseGenericSetting, register_setting

@register_setting
class BrandSettings(BaseGenericSetting):
    public_wordmark = models.ForeignKey("wagtailimages.Image", null=True, blank=True, on_delete=models.SET_NULL, related_name="+", verbose_name="Логотип публичного сайта")
    panels = [FieldPanel("public_wordmark")]

    class Meta:
        verbose_name = "Фирменная графика"
