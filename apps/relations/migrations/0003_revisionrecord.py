from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
class Migration(migrations.Migration):
    dependencies = [("relations","0002_slughistory"), migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [migrations.CreateModel(name="RevisionRecord", fields=[
        ("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),
        ("namespace",models.CharField(max_length=32)),
        ("material_id",models.PositiveBigIntegerField()),
        ("version",models.CharField(max_length=40)),
        ("status",models.CharField(max_length=16,choices=[("draft","Черновик"),("review","На валидации"),("changes","На доработке"),("validated","Валидирована"),("published","Опубликована"),("archived","Архивная")],default="draft")),
        ("snapshot",models.JSONField(default=dict)),
        ("changelog",models.TextField(blank=True)),
        ("review_notes",models.TextField(blank=True)),
        ("created_at",models.DateTimeField(auto_now_add=True)),
        ("updated_at",models.DateTimeField(auto_now=True)),
        ("validated_at",models.DateTimeField(null=True,blank=True)),
        ("published_at",models.DateTimeField(null=True,blank=True)),
        ("author",models.ForeignKey(null=True,on_delete=django.db.models.deletion.SET_NULL,related_name="+",to=settings.AUTH_USER_MODEL)),
        ("reviewer",models.ForeignKey(null=True,blank=True,on_delete=django.db.models.deletion.SET_NULL,related_name="+",to=settings.AUTH_USER_MODEL)),
    ],options={"ordering":["-created_at"],"constraints":[models.UniqueConstraint(fields=("namespace","material_id","version"),name="unique_material_revision"),models.UniqueConstraint(fields=("namespace","material_id"),condition=models.Q(status="published"),name="one_published_material_revision")]})]
