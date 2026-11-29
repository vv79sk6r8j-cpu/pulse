from django.db import migrations, models
class Migration(migrations.Migration):
    dependencies = [("documents","0002_catalog_fields")]
    operations = [migrations.AddField("document","visibility",models.CharField(max_length=16, choices=[("normal","Обычный"),("hidden","Скрыт"),("blocked","Заблокирован"),("archived","Архив")],default="normal"))]
