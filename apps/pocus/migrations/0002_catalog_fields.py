from django.db import migrations, models
class Migration(migrations.Migration):
    dependencies = [("pocus", "0001_initial")]
    operations = [
        migrations.AddField(model_name="protocol", name="description", field=models.TextField(blank=True)),
        migrations.AddField(model_name="protocol", name="position", field=models.PositiveIntegerField(default=0)),
    ]
