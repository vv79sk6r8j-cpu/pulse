from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("banners", "0001_initial")]
    operations = [
        migrations.CreateModel(name="Banner", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("title", models.CharField(max_length=160, verbose_name="Заголовок")),
            ("body", models.TextField(blank=True, verbose_name="Текст")),
            ("enabled", models.BooleanField(default=False, verbose_name="Показывать")),
            ("position", models.PositiveIntegerField(default=0, verbose_name="Порядок")),
            ("starts_at", models.DateTimeField(null=True, blank=True, verbose_name="Начало показа")),
            ("ends_at", models.DateTimeField(null=True, blank=True, verbose_name="Окончание показа")),
        ], options={"verbose_name": "Баннер", "ordering": ["position", "pk"], "constraints": [models.CheckConstraint(condition=models.Q(starts_at__isnull=True) | models.Q(ends_at__isnull=True) | models.Q(ends_at__gt=models.F("starts_at")), name="banners_valid_period")]}),
    ]
