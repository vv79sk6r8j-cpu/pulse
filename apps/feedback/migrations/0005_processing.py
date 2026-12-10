from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [("feedback", "0004_idea_categories"), migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.AddField(model_name="feedbacksubmission", name="processed_at", field=models.DateTimeField(null=True, blank=True, verbose_name="Обработано")),
        migrations.AddField(model_name="feedbacksubmission", name="processed_by", field=models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=django.db.models.deletion.SET_NULL, related_name="processed_feedback", verbose_name="Обработал")),
        migrations.AlterField(model_name="feedbacksubmission", name="status", field=models.CharField(max_length=12, choices=[("new","Новое"),("review","Отложено"),("closed","Обработано")], default="new", verbose_name="Статус")),
    ]
