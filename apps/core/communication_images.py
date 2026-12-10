from django.core.exceptions import ValidationError
from PIL import Image


def validate_communication_image(value):
    if not value:
        return
    if value.size > 2 * 1024 * 1024:
        raise ValidationError("Максимальный размер файла — 2 МБ.")
    try:
        value.seek(0)
        with Image.open(value) as image:
            if image.format not in {"JPEG", "PNG", "WEBP"}:
                raise ValidationError("Допустимые форматы: JPEG, PNG, WebP.")
            if max(image.size) > 4096 or getattr(image, "is_animated", False):
                raise ValidationError("Только статические изображения до 4096 × 4096 пикселей.")
            image.verify()
    except (OSError, ValueError, Image.DecompressionBombError):
        raise ValidationError("Не удалось прочитать изображение.")
    finally:
        value.seek(0)
