from io import BytesIO

from django.core.exceptions import ValidationError
from django.db.models.fields.files import FieldFile
from PIL import Image


def validate_communication_image(value):
    if not value:
        return
    limit = 2 * 1024 * 1024
    try:
        if value.size > limit:
            raise ValidationError("Максимальный размер файла — 2 МБ.")
        if isinstance(value, FieldFile) and value._committed:
            # Read persisted media independently of Django's cached file handle.
            with value.storage.open(value.name, "rb") as source:
                payload = source.read(limit + 1)
        else:
            value.seek(0)
            try:
                payload = value.read(limit + 1)
            finally:
                value.seek(0)
        if len(payload) > limit:
            raise ValidationError("Максимальный размер файла — 2 МБ.")
        with Image.open(BytesIO(payload)) as image:
            if image.format not in {"JPEG", "PNG", "WEBP"}:
                raise ValidationError("Допустимые форматы: JPEG, PNG, WebP.")
            if max(image.size) > 4096 or getattr(image, "is_animated", False):
                raise ValidationError("Только статические изображения до 4096 × 4096 пикселей.")
            image.verify()
    except (OSError, ValueError, Image.DecompressionBombError):
        raise ValidationError("Не удалось прочитать изображение.")
