from django.db import migrations, models
from apps.core.communication_images import validate_communication_image


class Migration(migrations.Migration):
    dependencies = [("stories", "0002_content")]
    operations = [migrations.AddField(model_name="story", name="image", field=models.ImageField(upload_to="stories/%Y/%m/", blank=True, validators=[validate_communication_image], verbose_name="Изображение", help_text="JPEG, PNG, WebP; до 2 МБ, до 4096 × 4096 px. Рекомендуется вертикальное изображение 1080 × 1920 (9:16)."))]
