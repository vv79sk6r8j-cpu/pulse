from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [("feedback", "0002_submission")]
    operations = [
        migrations.AddField(model_name="feedbacksettings", name="allow_errors", field=models.BooleanField(default=True, verbose_name="Разрешить сообщения об ошибках")),
        migrations.AddField(model_name="feedbacksettings", name="allow_ideas", field=models.BooleanField(default=True, verbose_name="Разрешить предложения идей")),
        migrations.AddField(model_name="feedbacksettings", name="allow_guests", field=models.BooleanField(default=True, verbose_name="Принимать обращения от гостей")),
        migrations.AddField(model_name="feedbacksettings", name="require_guest_contact", field=models.BooleanField(default=False, verbose_name="Требовать контакт гостя")),
        migrations.AddField(model_name="feedbacksettings", name="guest_captcha", field=models.BooleanField(default=True, verbose_name="SmartCaptcha для гостей")),
        migrations.AddField(model_name="feedbacksettings", name="hourly_limit", field=models.PositiveIntegerField(default=5, verbose_name="Лимит обращений в час")),
    ]
