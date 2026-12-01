import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("references", "0004_clinical_block"),
        ("relations", "0011_archive_permission"),
    ]

    operations = [
        migrations.CreateModel(
            name="ICD10Identity",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("key", models.CharField(max_length=150, unique=True)),
            ],
        ),
        migrations.CreateModel(
            name="ICD10Dataset",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("source_url", models.URLField(max_length=1000)),
                ("source_edition", models.CharField(max_length=250)),
                ("effective_date", models.DateField(blank=True, null=True)),
                ("source_sha256", models.CharField(max_length=64)),
                ("imported_at", models.DateTimeField(auto_now_add=True)),
                ("import_report", models.JSONField(blank=True, default=dict)),
                ("revision", models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, related_name="icd10_dataset", to="relations.revisionrecord")),
            ],
        ),
        migrations.CreateModel(
            name="ICD10Node",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("code", models.CharField(max_length=80)),
                ("normalized_code", models.CharField(db_index=True, max_length=80)),
                ("title", models.CharField(max_length=500)),
                ("kind", models.CharField(choices=[("chapter", "Класс"), ("block", "Блок"), ("category", "Рубрика"), ("subcategory", "Подрубрика")], max_length=16)),
                ("position", models.PositiveIntegerField(default=0)),
                ("is_leaf", models.BooleanField(default=False)),
                ("is_codable", models.BooleanField(default=False)),
                ("notes", models.TextField(blank=True)),
                ("inclusions", models.JSONField(blank=True, default=list)),
                ("exclusions", models.JSONField(blank=True, default=list)),
                ("cross_references", models.JSONField(blank=True, default=list)),
                ("synonyms", models.JSONField(blank=True, default=list)),
                ("dataset", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="nodes", to="references.icd10dataset")),
                ("identity", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="versions", to="references.icd10identity")),
                ("parent", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name="children", to="references.icd10node")),
            ],
            options={
                "ordering": ["position", "pk"],
                "constraints": [
                    models.UniqueConstraint(fields=("dataset", "identity"), name="icd10_unique_identity_version"),
                    models.UniqueConstraint(condition=models.Q(kind__in=["category", "subcategory"]), fields=("dataset", "normalized_code"), name="icd10_unique_diagnostic_code"),
                    models.CheckConstraint(condition=models.Q(is_codable=False) | models.Q(kind__in=["category", "subcategory"]), name="icd10_codable_diagnostic_kind"),
                ],
            },
        ),
    ]
