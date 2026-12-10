from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(name="Favorite", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("kind", models.CharField(choices=[("clinical_content","Статья"),("calculators","Калькулятор"),("documents","Документ"),("pocus","POCUS"),("icd10","МКБ-10"),("kes","КЭС")], max_length=32)),
            ("target_key", models.CharField(max_length=250)),
            ("created_at", models.DateTimeField(auto_now_add=True)),
            ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="favorites", to=settings.AUTH_USER_MODEL)),
        ], options={"ordering":["-created_at","-pk"],"constraints":[
            models.UniqueConstraint(fields=("user","kind","target_key"), name="favorite_unique_target"),
            models.CheckConstraint(condition=models.Q(kind__in=["clinical_content","calculators","documents","pocus","icd10","kes"]) & ~models.Q(target_key=""), name="favorite_valid_target"),
        ]}),
    ]
