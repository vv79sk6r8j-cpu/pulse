from django.db import models
from wagtail.contrib.settings.models import BaseGenericSetting, register_setting

@register_setting
class BillingSettings(BaseGenericSetting):
    enabled = models.BooleanField(default=False, verbose_name="Включено")
    class Meta:
        verbose_name = "Оплаты и подписки"
