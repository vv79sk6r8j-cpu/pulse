from django.db import migrations, models
from apps.core.audience import validate_filters, validate_ids


class Migration(migrations.Migration):
    dependencies = [("banners", "0003_image")]
    operations = [
        migrations.AddField(model_name="banner", name="audience_mode", field=models.CharField(max_length=16, choices=[("all", "Все посетители"), ("authenticated", "Авторизованные"), ("filters", "По фильтрам"), ("ids", "По ID"), ("both", "Фильтры и ID")], default="all", verbose_name="Аудитория")),
        migrations.AddField(model_name="banner", name="audience_filters", field=models.JSONField(default=dict, blank=True, validators=[validate_filters], verbose_name="Фильтры аудитории")),
        migrations.AddField(model_name="banner", name="audience_ids", field=models.JSONField(default=list, blank=True, validators=[validate_ids], verbose_name="ID пользователей")),
    ]
