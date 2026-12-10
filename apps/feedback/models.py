from django.db import models
from django.core.exceptions import ValidationError
from wagtail.contrib.settings.models import BaseGenericSetting, register_setting

DEFAULT_CATEGORIES = "Новый функционал\nКалькуляторы и шкалы\nКлинические материалы\nДокументы\nДизайн и удобство использования\nДругое"

def validate_categories(value):
    items = [line.strip() for line in value.splitlines() if line.strip()]
    if not items or len(items) > 50 or any(len(item) > 120 for item in items) or len({item.casefold() for item in items}) != len(items):
        raise ValidationError("Укажите от 1 до 50 уникальных категорий, не более 120 символов каждая.")

@register_setting
class FeedbackSettings(BaseGenericSetting):
    enabled = models.BooleanField(default=False, verbose_name="Включено")
    allow_errors = models.BooleanField(default=True, verbose_name="Разрешить сообщения об ошибках")
    allow_ideas = models.BooleanField(default=True, verbose_name="Разрешить предложения идей")
    allow_guests = models.BooleanField(default=True, verbose_name="Принимать обращения от гостей")
    require_guest_contact = models.BooleanField(default=False, verbose_name="Требовать контакт гостя")
    guest_captcha = models.BooleanField(default=True, verbose_name="SmartCaptcha для гостей")
    hourly_limit = models.PositiveIntegerField(default=5, verbose_name="Лимит обращений в час")
    idea_categories = models.TextField(default=DEFAULT_CATEGORIES, validators=[validate_categories], verbose_name="Категории предложений", help_text="Одна категория на строку. Порядок строк определяет порядок в форме.")

    def category_choices(self):
        return [(line.strip(), line.strip()) for line in self.idea_categories.splitlines() if line.strip()]

    class Meta:
        verbose_name = "Обратная связь"


class FeedbackSubmission(models.Model):
    from django.conf import settings
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, verbose_name="Пользователь")
    contact = models.TextField(blank=True, verbose_name="Контакт на момент обращения")
    kind = models.CharField(max_length=8, choices=[("error", "Ошибка"), ("idea", "Идея")], verbose_name="Тип")
    category = models.CharField(max_length=120, blank=True, verbose_name="Категория")
    title = models.CharField(max_length=120, verbose_name="Заголовок")
    description = models.TextField(verbose_name="Описание")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Получено")
    status = models.CharField(max_length=12, choices=[("new", "Новое"), ("review", "Отложено"), ("closed", "Обработано")], default="new", verbose_name="Статус")
    processed_at = models.DateTimeField(null=True, blank=True, verbose_name="Обработано")
    processed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="processed_feedback", verbose_name="Обработал")
    notification_pending = models.BooleanField(default=True, verbose_name="Ожидает уведомления")

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Обращение"
        verbose_name_plural = "Обращения"
