from django.db import migrations
class Migration(migrations.Migration):
    dependencies = [("relations","0003_revisionrecord")]
    operations = [migrations.AlterModelOptions(name="revisionrecord", options={"ordering":["-created_at"],"permissions":[("validate_revisionrecord","Может валидировать редакцию"),("publish_revisionrecord","Может публиковать редакцию")]})]
