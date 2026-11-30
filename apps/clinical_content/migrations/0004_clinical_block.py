from django.db import migrations, models

def forward(apps, schema_editor):
    apps.get_model("clinical_content","Article").objects.filter(visibility="blocked").update(clinical_blocked=True,visibility="normal")

def backward(apps, schema_editor):
    apps.get_model("clinical_content","Article").objects.filter(clinical_blocked=True).update(visibility="blocked")

class Migration(migrations.Migration):
    dependencies = [("clinical_content","0003_visibility")]
    operations = [
        migrations.AddField("article","clinical_blocked",models.BooleanField(default=False)),
        migrations.RunPython(forward,backward),
        migrations.AlterField("article","visibility",models.CharField(max_length=16,choices=[("normal","Обычный"),("hidden","Скрыт"),("archived","Архив")],default="normal")),
    ]
