from django.db import migrations, models
def seed(apps, schema_editor):
    Model = apps.get_model("documents", "Document")
    for key in ["preoperative-questionnaire","preoperative-examination","anesthesia-preparation"]:
        Model.objects.create(slug=key.lower(), title=key, legacy_key=key, published=True)
class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(name="Document", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("slug", models.SlugField(max_length=100, unique=True)),
            ("title", models.CharField(max_length=250)),
            ("legacy_key", models.CharField(blank=True, max_length=100, null=True, unique=True)),
            ("published", models.BooleanField(default=False)),
        ], options={"abstract": False}),
        migrations.RunPython(seed, migrations.RunPython.noop),
    ]
