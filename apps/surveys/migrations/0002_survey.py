from django.db import migrations, models
import django.db.models.deletion
from apps.core.audience import MODES, validate_filters, validate_ids
from apps.surveys.models import validate_options

class Migration(migrations.Migration):
    dependencies = [("surveys", "0001_initial")]
    operations = [
        migrations.CreateModel(name="Survey", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("title", models.CharField(max_length=160, verbose_name="Заголовок")),
            ("question", models.TextField(verbose_name="Вопрос")),
            ("options", models.JSONField(default=list, validators=[validate_options], verbose_name="Варианты ответа")),
            ("enabled", models.BooleanField(default=False, verbose_name="Показывать")),
            ("position", models.PositiveIntegerField(default=0, verbose_name="Приоритет")),
            ("starts_at", models.DateTimeField(null=True, blank=True, verbose_name="Начало показа")),
            ("ends_at", models.DateTimeField(null=True, blank=True, verbose_name="Окончание показа")),
            ("placement", models.CharField(max_length=16, choices=[("center","По центру"),("corner","Справа снизу")], default="corner", verbose_name="Формат показа")),
            ("delay_seconds", models.PositiveIntegerField(default=10, verbose_name="Задержка появления, с")),
            ("audience_mode", models.CharField(max_length=16, choices=MODES, default="all", verbose_name="Аудитория")),
            ("audience_filters", models.JSONField(default=dict, blank=True, validators=[validate_filters], verbose_name="Фильтры аудитории")),
            ("audience_ids", models.JSONField(default=list, blank=True, validators=[validate_ids], verbose_name="ID пользователей")),
        ], options={"verbose_name":"Опрос","ordering":["position","pk"],"constraints":[models.CheckConstraint(condition=models.Q(starts_at__isnull=True) | models.Q(ends_at__isnull=True) | models.Q(ends_at__gt=models.F("starts_at")), name="surveys_valid_period")]}),
        migrations.CreateModel(name="SurveyResponse", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("respondent_key", models.CharField(max_length=64)),
            ("answer", models.CharField(max_length=250)),
            ("created_at", models.DateTimeField(auto_now_add=True)),
            ("survey", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="responses", to="surveys.survey")),
        ], options={"constraints":[models.UniqueConstraint(fields=["survey","respondent_key"], name="survey_one_response")]}),
    ]
