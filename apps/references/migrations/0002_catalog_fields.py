from django.db import migrations, models
class Migration(migrations.Migration):
    dependencies = [("references", "0001_initial")]
    operations = [
        migrations.AddField(model_name="reference", name="description", field=models.TextField(blank=True)),
        migrations.AddField(model_name="reference", name="position", field=models.PositiveIntegerField(default=0)),
    ]
