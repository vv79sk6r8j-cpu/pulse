from django.db import migrations, models
class Migration(migrations.Migration):
    dependencies = [("surveys", "0002_survey")]
    operations = [migrations.AddField(model_name="survey", name="repeat_hours", field=models.PositiveIntegerField(default=24, verbose_name="Повтор после закрытия, ч", help_text="0 — не повторять в этом браузере."))]
