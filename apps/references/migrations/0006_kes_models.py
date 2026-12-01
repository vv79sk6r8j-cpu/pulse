from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("references", "0005_icd10identity_icd10dataset_icd10node"),
    ]
    operations = [
        migrations.CreateModel(
            name="KESRegion",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("code", models.CharField(max_length=16, unique=True)),
                ("title", models.CharField(max_length=150)),
                ("enabled", models.BooleanField(default=False)),
            ],
        ),
        migrations.CreateModel(
            name="KESDataset",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("year", models.PositiveSmallIntegerField()),
                ("source_url", models.URLField(max_length=1000)),
                ("source_edition", models.CharField(max_length=250)),
                ("source_sha256", models.CharField(max_length=64)),
                ("imported_at", models.DateTimeField(auto_now_add=True)),
                ("import_report", models.JSONField(blank=True, default=dict)),
                ("region", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to="references.kesregion")),
                ("revision", models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, related_name="kes_dataset", to="relations.revisionrecord")),
            ],
        ),
        migrations.CreateModel(
            name="KESGroup",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("key", models.SlugField(max_length=80)),
                ("title", models.CharField(max_length=250)),
                ("profile", models.CharField(choices=[("anesthesia", "Анестезиология"), ("intensive_care", "Реаниматология")], max_length=32)),
                ("age_group", models.CharField(choices=[("adult", "Взрослые"), ("child", "Дети")], max_length=16)),
                ("source_title", models.TextField()),
                ("source_url", models.URLField(blank=True, max_length=1000)),
                ("effective_from", models.DateField()),
                ("effective_to", models.DateField()),
                ("position", models.PositiveIntegerField(default=0)),
                ("dataset", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="groups", to="references.kesdataset")),
            ],
            options={"ordering": ["position", "pk"], "constraints": [
                models.UniqueConstraint(fields=("dataset", "key"), name="kes_unique_group"),
                models.CheckConstraint(condition=models.Q(effective_to__gte=models.F("effective_from")), name="kes_valid_period"),
            ]},
        ),
        migrations.CreateModel(
            name="KESEntry",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("code", models.CharField(max_length=80)),
                ("normalized_code", models.CharField(db_index=True, max_length=80)),
                ("nomenclature_codes", models.JSONField(blank=True, default=list)),
                ("title", models.TextField()),
                ("position", models.PositiveIntegerField(default=0)),
                ("group", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="entries", to="references.kesgroup")),
            ],
            options={"ordering": ["position", "pk"], "constraints": [
                models.UniqueConstraint(fields=("group", "normalized_code"), name="kes_unique_group_code"),
            ]},
        ),
    ]
