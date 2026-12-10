from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [("feedback", "0001_initial"), migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [migrations.CreateModel(name="FeedbackSubmission", fields=[
        ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
        ("contact", models.TextField(blank=True, verbose_name="Контакт на момент обращения")),
        ("kind", models.CharField(max_length=8, choices=[("error", "Ошибка"), ("idea", "Идея")], verbose_name="Тип")),
        ("category", models.CharField(max_length=120, blank=True, verbose_name="Категория")),
        ("title", models.CharField(max_length=120, verbose_name="Заголовок")),
        ("description", models.TextField(verbose_name="Описание")),
        ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Получено")),
        ("status", models.CharField(max_length=12, choices=[("new", "Новое"), ("review", "В работе"), ("closed", "Закрыто")], default="new", verbose_name="Статус")),
        ("notification_pending", models.BooleanField(default=True, verbose_name="Ожидает уведомления")),
        ("user", models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=django.db.models.deletion.SET_NULL, verbose_name="Пользователь")),
    ], options={"ordering":["-created_at"],"verbose_name":"Обращение","verbose_name_plural":"Обращения"})]
