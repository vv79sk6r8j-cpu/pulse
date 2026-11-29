from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
class Migration(migrations.Migration):
    dependencies = [("relations","0005_split_changelog"), migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [migrations.CreateModel(name="RevisionEvent", fields=[
        ("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),
        ("previous_status",models.CharField(max_length=16,blank=True)),
        ("new_status",models.CharField(max_length=16)),
        ("comment",models.TextField(blank=True)),
        ("created_at",models.DateTimeField(auto_now_add=True)),
        ("actor",models.ForeignKey(null=True,on_delete=django.db.models.deletion.SET_NULL,to=settings.AUTH_USER_MODEL)),
        ("revision",models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,related_name="events",to="relations.revisionrecord")),
    ],options={"ordering":["created_at","pk"]})]
