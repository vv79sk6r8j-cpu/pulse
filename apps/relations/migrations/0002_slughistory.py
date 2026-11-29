from django.db import migrations, models
class Migration(migrations.Migration):
    dependencies = [("relations","0001_initial")]
    operations = [migrations.CreateModel(name="SlugHistory", fields=[
        ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
        ("namespace", models.CharField(max_length=32)),
        ("slug", models.SlugField(max_length=100)),
        ("material_id", models.PositiveBigIntegerField()),
    ], options={"constraints":[models.UniqueConstraint(fields=("namespace","slug"),name="unique_material_old_slug")]})]
