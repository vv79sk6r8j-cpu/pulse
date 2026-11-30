from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [("calculators", "0005_calculatorartifact")]
    operations = [
        migrations.RemoveConstraint(model_name="calculatorartifact", name="calculator_artifact_unique"),
        migrations.AddConstraint(model_name="calculatorartifact", constraint=models.UniqueConstraint(fields=["calculator", "sha256", "git_commit"], name="calculator_artifact_unique")),
    ]
