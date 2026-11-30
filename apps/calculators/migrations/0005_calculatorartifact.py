from django.db import migrations, models
import django.db.models.deletion
import django.core.validators

class Migration(migrations.Migration):
    dependencies = [("calculators","0004_clinical_block")]
    operations = [migrations.CreateModel(name="CalculatorArtifact",fields=[("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),("sha256",models.CharField(max_length=64,validators=[django.core.validators.RegexValidator("^[0-9a-f]{64}$")])),("git_commit",models.CharField(max_length=40,validators=[django.core.validators.RegexValidator("^[0-9a-f]{40}$")])),("ci_run",models.PositiveBigIntegerField()),("created_at",models.DateTimeField(auto_now_add=True)),("calculator",models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,related_name="artifacts",to="calculators.calculator"))],options={"constraints":[models.UniqueConstraint(fields=("calculator","sha256"),name="calculator_artifact_unique")]})]
