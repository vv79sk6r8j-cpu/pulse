from django.db import migrations, models
class Migration(migrations.Migration):
    dependencies = [("documents", "0001_initial")]
    operations = [
        migrations.AddField(model_name="document", name="description", field=models.TextField(blank=True)),
        migrations.AddField(model_name="document", name="position", field=models.PositiveIntegerField(default=0)),
    ]
