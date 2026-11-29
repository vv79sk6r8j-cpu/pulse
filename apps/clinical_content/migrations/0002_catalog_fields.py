from django.db import migrations, models
class Migration(migrations.Migration):
    dependencies = [("clinical_content", "0001_initial")]
    operations = [
        migrations.AddField(model_name="article", name="description", field=models.TextField(blank=True)),
        migrations.AddField(model_name="article", name="position", field=models.PositiveIntegerField(default=0)),
    ]
