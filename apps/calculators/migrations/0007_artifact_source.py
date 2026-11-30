from django.db import migrations, models
from django.core.validators import RegexValidator

class Migration(migrations.Migration):
    dependencies = [("calculators", "0006_artifact_commit_identity")]
    operations = [
        migrations.AddField(model_name="calculatorartifact", name="source_sha256",
            field=models.CharField(max_length=64, blank=True, default="", validators=[RegexValidator(r"^[0-9a-f]{64}$")])),
        migrations.AddField(model_name="calculatorartifact", name="source_text",
            field=models.TextField(blank=True, default="")),
    ]
