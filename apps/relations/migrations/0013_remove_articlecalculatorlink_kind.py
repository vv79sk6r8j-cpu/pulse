from django.db import migrations

class Migration(migrations.Migration):
    dependencies = [("relations", "0012_articlecalculatorlink_metadata")]
    operations = [
        migrations.RemoveField(model_name="articlecalculatorlink", name="kind"),
    ]
