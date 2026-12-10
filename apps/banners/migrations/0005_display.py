from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [("banners", "0004_audience")]
    operations = [
        migrations.AddField(model_name="banner", name="target_url", field=models.URLField(blank=True, verbose_name="Целевая ссылка")),
        migrations.AddField(model_name="banner", name="format", field=models.CharField(max_length=16, choices=[("wide","Широкий"),("standard","Стандартный"),("compact","Компактный")], default="wide", verbose_name="Формат")),
        migrations.AddField(model_name="banner", name="placement", field=models.CharField(max_length=16, choices=[("home","Главная страница")], default="home", editable=False, verbose_name="Место показа")),
        migrations.AddField(model_name="banner", name="presentation", field=models.CharField(max_length=16, choices=[("builder","Конструктор"),("image","Готовое изображение")], default="builder", verbose_name="Оформление")),
    ]
