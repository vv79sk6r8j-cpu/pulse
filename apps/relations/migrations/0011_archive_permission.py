from django.db import migrations

class Migration(migrations.Migration):
    dependencies = [("relations","0010_materialvisibilityevent")]
    operations = [migrations.AlterModelOptions("materialvisibilityevent",options={"permissions":[("manage_material_visibility","Может управлять административной видимостью"),("archive_material","Может архивировать материал")]})]
