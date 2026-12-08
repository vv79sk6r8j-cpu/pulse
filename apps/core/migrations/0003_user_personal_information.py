from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("core", "0002_seed_sections")]
    operations = [
        migrations.AddField(model_name="user", name="patronymic", field=models.CharField("Отчество", max_length=150, blank=True)),
        migrations.AddField(model_name="user", name="phone", field=models.CharField("Номер телефона", max_length=32, blank=True)),
        migrations.AddField(model_name="user", name="telegram", field=models.CharField("Telegram", max_length=64, blank=True)),
        migrations.AddField(model_name="user", name="workplace", field=models.CharField("Место работы", max_length=250, blank=True)),
        migrations.AddField(model_name="user", name="job_title", field=models.CharField("Должность", max_length=150, blank=True)),
        migrations.AddField(model_name="user", name="specialty", field=models.CharField("Специальность", max_length=150, blank=True)),
        migrations.AddField(model_name="user", name="country", field=models.CharField("Страна", max_length=100, blank=True)),
        migrations.AddField(model_name="user", name="region", field=models.CharField("Субъект РФ", max_length=150, blank=True)),
        migrations.AddField(model_name="user", name="city", field=models.CharField("Город", max_length=150, blank=True)),
        migrations.AddField(model_name="user", name="gender", field=models.CharField("Пол", max_length=16, blank=True, choices=[["male","Мужской"],["female","Женский"]])),
        migrations.AddField(model_name="user", name="academic_degree", field=models.CharField("Учёная степень", max_length=32, blank=True, choices=[["none","Нет"],["candidate","Кандидат наук"],["doctor","Доктор наук"],["other","Другая"]])),
    ]
