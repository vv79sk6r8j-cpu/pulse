from django.db import migrations, models
from apps.core.communication_images import validate_communication_image


class Migration(migrations.Migration):
    dependencies = [("banners", "0002_content")]
    operations = [migrations.AddField(model_name="banner", name="image", field=models.ImageField(upload_to="banners/%Y/%m/", blank=True, validators=[validate_communication_image], verbose_name="Изображение", help_text="JPEG, PNG, WebP; до 2 МБ, до 4096 × 4096 px. Рекомендуется: широкий 1600 × 600, стандартный 1280 × 720, компактный 1200 × 400."))]
