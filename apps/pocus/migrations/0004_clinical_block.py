from django.db import migrations, models

def forward(apps, schema_editor):
    apps.get_model("pocus","Protocol").objects.filter(visibility="blocked").update(clinical_blocked=True,visibility="normal")

def backward(apps, schema_editor):
    apps.get_model("pocus","Protocol").objects.filter(clinical_blocked=True).update(visibility="blocked")

class Migration(migrations.Migration):
    dependencies = [("pocus","0003_visibility")]
    operations = [
        migrations.AddField("protocol","clinical_blocked",models.BooleanField(default=False)),
        migrations.RunPython(forward,backward),
        migrations.AlterField("protocol","visibility",models.CharField(max_length=16,choices=[("normal","Обычный"),("hidden","Скрыт"),("archived","Архив")],default="normal")),
    ]
