from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [("stories", "0004_audience")]
    operations = [
        migrations.AddField(model_name="story", name="target_url", field=models.URLField(blank=True, verbose_name="Целевая ссылка")),
    ]
