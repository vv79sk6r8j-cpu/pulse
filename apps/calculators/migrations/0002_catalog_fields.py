from django.db import migrations, models
class Migration(migrations.Migration):
    dependencies = [("calculators", "0001_initial")]
    operations = [
        migrations.AddField(model_name="calculator", name="description", field=models.TextField(blank=True)),
        migrations.AddField(model_name="calculator", name="position", field=models.PositiveIntegerField(default=0)),
    ]
