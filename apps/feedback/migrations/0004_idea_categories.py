from django.db import migrations, models
import apps.feedback.models

class Migration(migrations.Migration):
    dependencies = [("feedback", "0003_settings")]
    operations = [migrations.AddField(model_name="feedbacksettings", name="idea_categories", field=models.TextField(default="Новый функционал\nКалькуляторы и шкалы\nКлинические материалы\nДокументы\nДизайн и удобство использования\nДругое", validators=[apps.feedback.models.validate_categories], verbose_name="Категории предложений", help_text="Одна категория на строку. Порядок строк определяет порядок в форме."))]
