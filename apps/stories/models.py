from django.db import models
from apps.core.audience import MODES, validate_filters, validate_ids, matches_audience
from apps.core.communication_images import validate_communication_image
from wagtail.contrib.settings.models import BaseGenericSetting, register_setting

@register_setting
class StoriesSettings(BaseGenericSetting):
    enabled = models.BooleanField(default=False, verbose_name="Включено")
    class Meta:
        verbose_name = "Stories"


class Story(models.Model):
    target_url = models.URLField(blank=True, verbose_name="Целевая ссылка")
    audience_mode = models.CharField(max_length=16, choices=MODES, default="all", verbose_name="Аудитория")
    audience_filters = models.JSONField(default=dict, blank=True, validators=[validate_filters], verbose_name="Фильтры аудитории")
    audience_ids = models.JSONField(default=list, blank=True, validators=[validate_ids], verbose_name="ID пользователей")

    def matches_user(self, user):
        return matches_audience(user, self.audience_mode, self.audience_filters, self.audience_ids)

    image = models.ImageField(upload_to="stories/%Y/%m/", blank=True, validators=[validate_communication_image], verbose_name="Изображение", help_text="JPEG, PNG, WebP; до 2 МБ, до 4096 × 4096 px. Рекомендуется вертикальное изображение 1080 × 1920 (9:16).")
    title = models.CharField(max_length=160, verbose_name="Заголовок")
    body = models.TextField(blank=True, verbose_name="Текст")
    enabled = models.BooleanField(default=False, verbose_name="Показывать")
    position = models.PositiveIntegerField(default=0, verbose_name="Порядок")
    starts_at = models.DateTimeField(null=True, blank=True, verbose_name="Начало показа")
    ends_at = models.DateTimeField(null=True, blank=True, verbose_name="Окончание показа")

    class Meta:
        verbose_name = "Сторис"
        ordering = ["position", "pk"]
        constraints = [models.CheckConstraint(condition=models.Q(starts_at__isnull=True) | models.Q(ends_at__isnull=True) | models.Q(ends_at__gt=models.F("starts_at")), name="stories_valid_period")]

    def __str__(self):
        return self.title

    @classmethod
    def visible(cls, at=None):
        from django.utils import timezone
        at = timezone.now() if at is None else at
        return cls.objects.filter(enabled=True).filter(
            models.Q(starts_at__isnull=True) | models.Q(starts_at__lte=at),
            models.Q(ends_at__isnull=True) | models.Q(ends_at__gt=at),
        )


class StoryEvent(models.Model):
    material = models.ForeignKey(Story, on_delete=models.CASCADE, related_name="events")
    kind = models.CharField(max_length=8, choices=[("view","Показ"),("click","Переход")])
    created_at = models.DateTimeField(auto_now_add=True)
