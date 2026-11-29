from django.db import migrations, models
class Migration(migrations.Migration):
    dependencies = [("pocus","0002_catalog_fields")]
    operations = [migrations.AddField("protocol","visibility",models.CharField(max_length=16, choices=[("normal","Обычный"),("hidden","Скрыт"),("blocked","Заблокирован"),("archived","Архив")],default="normal"))]
