from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("relations", "0011_archive_permission")]

    operations = [
        migrations.AddField(
            model_name="articlecalculatorlink", name="kind",
            field=models.CharField(max_length=20, default="related", choices=[
                ("related", "Связанный инструмент"),
                ("assessment", "Клиническая оценка"),
                ("calculation", "Расчёт"),
                ("monitoring", "Мониторинг"),
            ]),
        ),
        migrations.AddField(
            model_name="articlecalculatorlink", name="position",
            field=models.PositiveIntegerField(default=0),
        ),
        migrations.AddField(
            model_name="articlecalculatorlink", name="visible",
            field=models.BooleanField(default=True),
        ),
        migrations.AddField(
            model_name="articlecalculatorlink", name="description",
            field=models.TextField(blank=True, default=""),
        ),
        migrations.AlterModelOptions(
            name="articlecalculatorlink", options={"ordering": ["position", "pk"]},
        ),
    ]
