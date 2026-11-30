from django.db import migrations, models

def forward(apps, schema_editor):
    apps.get_model("documents","Document").objects.filter(visibility="blocked").update(clinical_blocked=True,visibility="normal")

def backward(apps, schema_editor):
    apps.get_model("documents","Document").objects.filter(clinical_blocked=True).update(visibility="blocked")

class Migration(migrations.Migration):
    dependencies = [("documents","0003_visibility")]
    operations = [
        migrations.AddField("document","clinical_blocked",models.BooleanField(default=False)),
        migrations.RunPython(forward,backward),
        migrations.AlterField("document","visibility",models.CharField(max_length=16,choices=[("normal","Обычный"),("hidden","Скрыт"),("archived","Архив")],default="normal")),
    ]
