from django.db import models
from wagtail.contrib.settings.models import BaseGenericSetting, register_setting

@register_setting
class SurveysSettings(BaseGenericSetting):
    enabled = models.BooleanField(default=False, verbose_name="Включено")
    class Meta:
        verbose_name = "Опросы"

from django.core.exceptions import ValidationError
from apps.core.audience import MODES, validate_filters, validate_ids


def validate_options(value):
    if not isinstance(value, list) or not 2 <= len(value) <= 20 or any(not isinstance(v, str) or not v.strip() or len(v)>250 for v in value):
        raise ValidationError("Укажите от 2 до 20 непустых вариантов ответа.")
    if len({v.strip().casefold() for v in value}) != len(value):
        raise ValidationError("Варианты ответа не должны повторяться.")


class Survey(models.Model):
    title = models.CharField(max_length=160, verbose_name="Заголовок")
    question = models.TextField(verbose_name="Вопрос")
    options = models.JSONField(default=list, validators=[validate_options], verbose_name="Варианты ответа")
    enabled = models.BooleanField(default=False, verbose_name="Показывать")
    position = models.PositiveIntegerField(default=0, verbose_name="Приоритет")
    starts_at = models.DateTimeField(null=True, blank=True, verbose_name="Начало показа")
    ends_at = models.DateTimeField(null=True, blank=True, verbose_name="Окончание показа")
    placement = models.CharField(max_length=16, choices=[("center","По центру"),("corner","Справа снизу")], default="corner", verbose_name="Формат показа")
    delay_seconds = models.PositiveIntegerField(default=10, verbose_name="Задержка появления, с")
    repeat_hours = models.PositiveIntegerField(default=24, verbose_name="Повтор после закрытия, ч", help_text="0 — не повторять в этом браузере.")
    audience_mode = models.CharField(max_length=16, choices=MODES, default="all", verbose_name="Аудитория")
    audience_filters = models.JSONField(default=dict, blank=True, validators=[validate_filters], verbose_name="Фильтры аудитории")
    audience_ids = models.JSONField(default=list, blank=True, validators=[validate_ids], verbose_name="ID пользователей")

    class Meta:
        verbose_name = "Опрос"
        ordering = ["position", "pk"]
        constraints = [models.CheckConstraint(condition=models.Q(starts_at__isnull=True) | models.Q(ends_at__isnull=True) | models.Q(ends_at__gt=models.F("starts_at")), name="surveys_valid_period")]

    def __str__(self):
        return self.title

    @classmethod
    def visible(cls, at=None):
        from django.utils import timezone
        at = timezone.now() if at is None else at
        return cls.objects.filter(enabled=True, audience_mode="all").filter(
            models.Q(starts_at__isnull=True) | models.Q(starts_at__lte=at),
            models.Q(ends_at__isnull=True) | models.Q(ends_at__gt=at))


class SurveyResponse(models.Model):
    survey = models.ForeignKey(Survey, on_delete=models.CASCADE, related_name="responses")
    respondent_key = models.CharField(max_length=64)
    answer = models.CharField(max_length=250)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["survey", "respondent_key"], name="survey_one_response")]
