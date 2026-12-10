from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [("banners", "0005_display")]
    operations = [migrations.CreateModel(name="BannerEvent", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("kind", models.CharField(max_length=8, choices=[("view","Показ"),("click","Переход")])), ("created_at", models.DateTimeField(auto_now_add=True)), ("material", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="events", to="banners.banner"))])]
