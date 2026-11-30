from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [("calculators", "0007_artifact_source"), ("relations", "0003_revisionrecord")]
    operations = [migrations.CreateModel(
        name="CandidateBuildRequest",
        fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("request_id", models.CharField(max_length=32, unique=True)),
            ("source_sha256", models.CharField(max_length=64)),
            ("candidate_identity", models.CharField(blank=True, default="", max_length=64)),
            ("updated_at", models.DateTimeField(auto_now=True)),
            ("revision", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, to="relations.revisionrecord")),
        ],
    )]
