from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [("core", "0003_user_personal_information"), ("wagtailimages", "0001_initial")]
    operations = [
        migrations.CreateModel(name="BrandSettings", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("public_wordmark", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="+", to="wagtailimages.image", verbose_name="Логотип публичного сайта")),
        ], options={"verbose_name":"Фирменная графика"}),
    ]
