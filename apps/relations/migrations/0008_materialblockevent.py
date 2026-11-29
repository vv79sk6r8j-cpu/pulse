from django.db import migrations, models
from django.conf import settings
import django.db.models.deletion
class Migration(migrations.Migration):
    dependencies = [("relations","0007_block_revision"), migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [migrations.CreateModel(name="MaterialBlockEvent", fields=[
        ("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),
        ("namespace",models.CharField(max_length=32)),
        ("material_id",models.PositiveBigIntegerField()),
        ("reason",models.TextField()),
        ("created_at",models.DateTimeField(auto_now_add=True)),
        ("actor",models.ForeignKey(null=True,on_delete=django.db.models.deletion.SET_NULL,to=settings.AUTH_USER_MODEL)),
    ])]
