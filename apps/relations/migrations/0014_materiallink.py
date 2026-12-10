from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("relations", "0013_remove_articlecalculatorlink_kind")]
    operations = [migrations.CreateModel(
        name="MaterialLink",
        fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("source_namespace", models.CharField(max_length=32, choices=[(k,k) for k in ("clinical_content","calculators","documents","pocus","references")])),
            ("source_id", models.PositiveBigIntegerField()),
            ("target_namespace", models.CharField(max_length=32, choices=[(k,k) for k in ("clinical_content","calculators","documents","pocus","references")])),
            ("target_id", models.PositiveBigIntegerField()),
            ("source_description", models.TextField(blank=True, default="")),
            ("target_description", models.TextField(blank=True, default="")),
            ("position", models.PositiveIntegerField(default=0)),
            ("visible", models.BooleanField(default=True))],
        options={"ordering":["position","pk"], "constraints":[models.UniqueConstraint(fields=["source_namespace","source_id","target_namespace","target_id"],name="unique_material_link"),models.CheckConstraint(condition=models.Q(source_namespace__lt=models.F("target_namespace")) | (models.Q(source_namespace=models.F("target_namespace")) & models.Q(source_id__lt=models.F("target_id"))),name="canonical_material_link")]},
    )]
