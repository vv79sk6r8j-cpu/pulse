from zipfile import ZipFile
from django import forms
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from wagtail.admin.forms.models import WagtailAdminModelForm
from .audience import FILTER_FIELDS, validate_ids, validate_filters


class AudienceForm(WagtailAdminModelForm):
    audience_filters = forms.JSONField(required=False, widget=forms.HiddenInput)
    audience_ids = forms.JSONField(required=False, widget=forms.HiddenInput)
    audience_id_file = forms.FileField(required=False, label="Импорт ID", help_text="CSV, TXT или XLSX, один ID в строке, до 1 МБ. Заменяет текущий список.")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if "options" in self.fields:
            self.fields["options"] = SurveyOptionsField(label="Варианты ответа", initial=getattr(self.instance, "options", []))
        user = get_user_model()
        for field in sorted(FILTER_FIELDS):
            values = list(user.objects.exclude(**{field:""}).order_by(field).values_list(field, flat=True).distinct())
            initial = (getattr(self.instance, "audience_filters", {}) or {}).get(field, [])
            values = sorted(set(values) | set(initial))
            self.fields["target_"+field] = forms.MultipleChoiceField(required=False, choices=[(v,v) for v in values], initial=initial, label=user._meta.get_field(field).verbose_name)
        mode = getattr(self.instance, "audience_mode", "all")
        query = user.objects.filter(is_active=True)
        filters = getattr(self.instance, "audience_filters", {}) or {}
        ids = getattr(self.instance, "audience_ids", []) or []
        try:
            validate_filters(filters)
            validate_ids(ids)
            if mode in ("filters", "both"):
                query = query.filter(**{field+"__in": values for field, values in filters.items()}) if filters else query.none()
            if mode in ("ids", "both"):
                query = query.filter(pk__in=ids)
            count = query.count() if mode in ("all", "authenticated", "filters", "ids", "both") else 0
        except ValidationError:
            count = 0
        self.fields["audience_count"] = forms.CharField(required=False, disabled=True, initial=str(count), label="Аудитория по сохранённым настройкам", help_text="Количество активных зарегистрированных пользователей. Анонимные посетители не учитываются.")
        if hasattr(self.instance, "placement") and self.instance._meta.model_name == "banner":
            self.fields["placement_display"] = forms.CharField(required=False, disabled=True, initial="Главная страница", label="Место показа", help_text="Другие страницы будут доступны в будущих версиях.")
        self.fields["target_ids"] = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows":3}), initial="\n".join(map(str,getattr(self.instance,"audience_ids",[]) or [])), label="ID пользователей (по одному в строке)")

    def clean(self):
        data = super().clean()
        image = data.get("image")
        kind = self.instance._meta.model_name
        if image and kind in ("banner", "story"):
            expected = (1080, 1920) if kind == "story" else {"wide": (1600, 600), "standard": (1280, 720), "compact": (1200, 400)}.get(data.get("format"))
            if expected:
                from PIL import Image
                from django.core.files.uploadedfile import UploadedFile
                try:
                    if isinstance(image, UploadedFile):
                        with Image.open(image) as decoded:
                            dimensions = decoded.size
                        image.seek(0)
                    else:
                        dimensions = (image.width, image.height)
                except (OSError, ValueError, AttributeError):
                    dimensions = None
                if dimensions != expected:
                    self.add_error("image", f"Требуется изображение {expected[0]} × {expected[1]} px.")
        filters = {field:data.get("target_"+field) for field in FILTER_FIELDS if data.get("target_"+field)}
        data["audience_filters"] = filters
        upload = data.get("audience_id_file")
        try:
            raw = data.get("target_ids","").split()
            if upload:
                if upload.size > 1024*1024:
                    raise ValueError("Файл больше 1 МБ.")
                if upload.name.lower().endswith(".xlsx"):
                    with ZipFile(upload) as archive:
                        if sum(item.file_size for item in archive.infolist()) > 16 * 1024 * 1024:
                            raise ValueError("Слишком большой распакованный XLSX.")
                    upload.seek(0)
                    from openpyxl import load_workbook
                    book = load_workbook(upload, read_only=True, data_only=True)
                    try:
                        raw = [str(row[0]) for row in book.active.iter_rows(values_only=True) if row and row[0] is not None]
                    finally:
                        book.close()
                elif upload.name.lower().endswith((".csv",".txt")):
                    raw = upload.read().decode("utf-8-sig").replace(";", " ").replace(",", " ").split()
                else:
                    raise ValueError("Недопустимый формат файла.")
            ids = sorted({int(v) for v in raw if v.strip().lower() != "id"})
            validate_ids(ids)
            if len(ids)>10000:
                raise ValueError("Не более 10 000 ID.")
            found = set(get_user_model().objects.filter(pk__in=ids).values_list("pk",flat=True))
            if found != set(ids):
                raise ValueError("Не найдены ID: "+", ".join(map(str,sorted(set(ids)-found)[:20])))
            data["audience_ids"] = ids
        except Exception as exc:
            self.add_error("audience_id_file", "Не удалось импортировать ID. Проверьте формат и существование пользователей.")
            return data
        mode = data.get("audience_mode")
        if mode in ("filters","both") and not filters:
            self.add_error("audience_mode","Выберите хотя бы один фильтр.")
        if mode in ("ids","both") and not ids:
            self.add_error("audience_mode","Укажите ID пользователей.")
        return data


class SurveyOptionsField(forms.CharField):
    widget = forms.Textarea

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("help_text", "От 2 до 20 вариантов, каждый с новой строки.")
        super().__init__(*args, **kwargs)

    def prepare_value(self, value):
        return "\n".join(value) if isinstance(value, list) else value

    def clean(self, value):
        from apps.surveys.models import validate_options
        options = [line.strip() for line in super().clean(value).splitlines() if line.strip()]
        validate_options(options)
        return options
