from django.db import migrations, models

def forward(apps, schema_editor):
    apps.get_model("references","Reference").objects.filter(visibility="blocked").update(clinical_blocked=True,visibility="normal")

def backward(apps, schema_editor):
    apps.get_model("references","Reference").objects.filter(clinical_blocked=True).update(visibility="blocked")

class Migration(migrations.Migration):
    dependencies = [("references","0003_visibility")]
    operations = [
        migrations.AddField("reference","clinical_blocked",models.BooleanField(default=False)),
        migrations.RunPython(forward,backward),
        migrations.AlterField("reference","visibility",models.CharField(max_length=16,choices=[("normal","Обычный"),("hidden","Скрыт"),("archived","Архив")],default="normal")),
    ]
