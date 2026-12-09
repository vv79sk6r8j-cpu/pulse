from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import UploadedFile
from PIL import Image, UnidentifiedImageError


def validate_avatar(value):
    if not isinstance(value, UploadedFile):
        return value
    if value.size > 5 * 1024 * 1024:
        raise ValidationError("Размер фотографии не должен превышать 5 МБ.")
    try:
        value.seek(0)
        with Image.open(value) as image:
            if image.format not in {"JPEG", "PNG", "WEBP"}:
                raise ValidationError("Допустимые форматы: JPEG, PNG, WebP.")
            if max(image.size) > 4096:
                raise ValidationError("Максимальный размер изображения: 4096 × 4096 пикселей.")
            image.verify()
    except (OSError, ValueError, UnidentifiedImageError, Image.DecompressionBombError):
        raise ValidationError("Не удалось прочитать изображение.")
    finally:
        value.seek(0)
    return value
