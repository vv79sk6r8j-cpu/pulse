from django import forms
from apps.relations.admin_views import DraftForm

DEFAULT_TEXTS = {
    "respLabel": "Частота дыхания",
    "sbpLabel": "Систолическое АД",
    "mentalLabel": "Изменение сознания (GCS < 15)",
    "placeholder": "Выберите",
    "normalLabel": "Нет — 0 баллов",
    "alteredLabel": "Да — 1 балл",
    "invalidInput": "Проверьте введённые значения и единицы измерения.",
    "resultLabel": "Результат",
    "interpretationLabel": "ИНТЕРПРЕТАЦИЯ",
    "highRisk": "2–3 балла: повышенный риск неблагоприятного исхода при подозрении на инфекцию. Требуется дальнейшая клиническая оценка.",
    "lowRisk": "0–1 балл: критерий повышенного риска qSOFA не достигнут; сепсис этим не исключается.",
    "calculateLabel": "Рассчитать",
    "resetLabel": "Сбросить поля",
    "copyLabel": "Копировать результат",
    "copiedLabel": "Скопировано",
    "copyError": "Не удалось скопировать результат.",
    "missingOption": "Выберите вариант."
}
LABELS = {
    "respLabel": "Подпись ЧДД",
    "sbpLabel": "Подпись САД",
    "mentalLabel": "Подпись сознания",
    "placeholder": "Пустой вариант",
    "normalLabel": "Ответ нет",
    "alteredLabel": "Ответ да",
    "invalidInput": "Ошибка ввода",
    "resultLabel": "Заголовок результата",
    "interpretationLabel": "Заголовок интерпретации",
    "highRisk": "Высокий риск",
    "lowRisk": "Низкий риск",
    "calculateLabel": "Кнопка расчёта",
    "resetLabel": "Кнопка сброса",
    "copyLabel": "Кнопка копирования",
    "copiedLabel": "Подтверждение копирования",
    "copyError": "Ошибка копирования",
    "missingOption": "Обязательный выбор"
}


INTERFACE_LABELS = {
    "backLabel": "Возврат к списку", "sourceLabel": "Первоисточник",
    "currentCreatinine": "Текущий креатинин", "previousCreatinine": "Предыдущий креатинин",
    "baselineCreatinine": "Исходный креатинин", "weight": "Масса тела",
    "urineVolume": "Объём мочи", "urineInterval": "Интервал диуреза",
}

def interface_label(key, value):
    if key in PASSPORT_LABELS:
        return PASSPORT_LABELS[key]
    if key in LABELS:
        return LABELS[key]
    if key in INTERFACE_LABELS:
        return INTERFACE_LABELS[key]
    if key.startswith("score") and key.endswith(("Name", "Detail")):
        score = key[5:].replace("Minus", "−")
        detail = score.endswith("Detail")
        score = score[:-6] if detail else score[:-4]
        return ("Описание" if detail else "Название") + " уровня RASS " + score
    if key.startswith(("uiText", "displayText")):
        return ("Элемент интерфейса: " if key.startswith("uiText") else "Отображаемый текст: ") + value[:100]
    return "Текст: " + value[:100]


PASSPORT_LABELS = {
    "category": "Категория", "title": "Название", "subtitle": "Подзаголовок / оригинальное название",
    "shortTitle": "Краткое название", "cardTitle": "Заголовок формы",
    "catalogDescription": "Описание в каталоге", "instruction": "Инструкция",
    "disclaimer": "Ограничения применения", "sourceLabel": "Первоисточник",
}

class CalculatorDraftForm(DraftForm):
    original_name = forms.CharField(label="Оригинальное название", required=False, max_length=250)
    population = forms.CharField(label="Целевая популяция", required=False, max_length=2000)
    applicability = forms.CharField(label="Область применения и ограничения", required=False, max_length=4000, widget=forms.Textarea)
    sources = forms.CharField(label="Библиография и ссылки на первоисточники", required=False, max_length=8000, widget=forms.Textarea)

    def passport_snapshot(self):
        return {key: self.cleaned_data[key] for key in ("original_name", "population", "applicability", "sources")}


    @property
    def passport_fields(self):
        return [field for field in self if not field.name.startswith("text_") and field.name not in ("artifact", "source_draft")] + [self["text_" + key] for key in PASSPORT_LABELS if "text_" + key in self.fields]

    @property
    def interface_fields(self):
        return [field for field in self if field.name.startswith("text_") and field.name[5:] not in PASSPORT_LABELS]


class QsofaDraftForm(CalculatorDraftForm):
    def __init__(self,*args,**kwargs):
        material_id = kwargs.pop("material_id", None)
        initial=dict(kwargs.get("initial") or {})
        texts={**DEFAULT_TEXTS,**initial.get("calculator_texts",{})}
        super().__init__(*args,**{**kwargs,"initial":initial})
        for key,value in texts.items():
            if key not in DEFAULT_TEXTS:
                continue
            self.fields["text_"+key]=forms.CharField(label=LABELS[key],max_length=2000,initial=value,widget=forms.Textarea(attrs={"rows":3}) if len(value)>100 else forms.TextInput)
        from .models import CalculatorArtifact
        artifacts = CalculatorArtifact.objects.filter(calculator_id=material_id).order_by("-created_at", "-pk")
        pin = initial.get("calculator_artifact") or {}
        selected = artifacts.filter(sha256=pin.get("sha256"), git_commit=pin.get("git_commit")).first()
        self.fields["artifact"] = forms.ModelChoiceField(
            queryset=artifacts, label="Проверенная сборка", required=False,
            initial=selected, empty_label="Сборка не выбрана")
        self.fields["artifact"].label_from_instance = lambda item: f"{item.git_commit[:12]} · SHA-256 {item.sha256[:12]} · CI {item.ci_run}"

        self.fields["source_draft"] = forms.CharField(
            label="Изменённый исходник qsofa.ts", required=False, strip=False,
            max_length=48000, initial=initial.get("calculator_source_draft", ""),
            widget=forms.Textarea(attrs={"rows": 15, "data-pulse-code-editor": "", "aria-label": "Изменённый исходник qsofa.ts"}),
            help_text="Вставьте полный исходник файла. Сохранение отменяет привязку сборки.")
    
    def content_snapshot(self):
        artifact = self.cleaned_data["artifact"]
        snapshot = {"calculator_texts":{key:self.cleaned_data["text_"+key] for key in DEFAULT_TEXTS},
                "calculator_artifact": {"sha256": artifact.sha256, "git_commit": artifact.git_commit} if artifact else None}

        if self.cleaned_data["source_draft"]:
            snapshot["calculator_source_draft"] = self.cleaned_data["source_draft"]
        elif "calculator_source_draft" in self.initial:
            raise forms.ValidationError("Нельзя удалить изменённый исходник обычным сохранением.")
        return {**snapshot, **self.passport_snapshot()}


class ScaleDraftForm(CalculatorDraftForm):
    """Draft source is editable; publication requires a verified rebuilt artifact."""
    def __init__(self, *args, **kwargs):
        material_id = kwargs.pop("material_id")
        super().__init__(*args, **kwargs)
        from .models import CalculatorArtifact, Calculator
        from .scale_texts import SCALE_TEXTS
        key = Calculator.objects.get(pk=material_id).legacy_key
        self.text_defaults = SCALE_TEXTS.get(key, {})
        for name, value in self.text_defaults.items():
            self.fields["text_" + name] = forms.CharField(label=interface_label(name, value), max_length=2000, initial=self.initial.get("calculator_texts", {}).get(name, value), widget=forms.Textarea(attrs={"rows": 3}), required=False)
        artifacts = CalculatorArtifact.objects.filter(calculator_id=material_id).order_by("-created_at", "-pk")
        pin = self.initial.get("calculator_artifact") or {}
        self.fields["artifact"] = forms.ModelChoiceField(queryset=artifacts, required=False,
            label="Проверенная сборка", initial=artifacts.filter(sha256=pin.get("sha256"), git_commit=pin.get("git_commit")).first())
        self.fields["artifact"].label_from_instance = lambda item: f"{item.git_commit[:12]} · SHA-256 {item.sha256[:12]} · CI {item.ci_run}"

        self.fields["source_draft"] = forms.CharField(
            label="Изменённый исходник инструмента", required=False, strip=False,
            max_length=48000, initial=self.initial.get("calculator_source_draft", ""),
            widget=forms.Textarea(attrs={"rows": 15, "data-pulse-code-editor": ""}),
            help_text="Для изменения подписей и интерпретаций используйте текстовые поля. Редактор исходника пока допускает только изменения отображаемого текста, резервных подписей и aria-label; изменения требуют новой проверенной сборки.")

    def content_snapshot(self):
        artifact = self.cleaned_data["artifact"]
        source = self.cleaned_data["source_draft"]
        if not source and "calculator_source_draft" in self.initial:
            raise forms.ValidationError("Нельзя удалить изменённый исходник обычным сохранением.")
        if not source and not artifact:
            raise forms.ValidationError("Выберите проверенную сборку.")
        snapshot = {"calculator_texts": {name: self.cleaned_data["text_" + name] or value for name, value in self.text_defaults.items()}, "calculator_artifact": {"sha256": artifact.sha256, "git_commit": artifact.git_commit} if artifact and not source else None}
        if source:
            snapshot["calculator_source_draft"] = source
        return {**snapshot, **self.passport_snapshot()}
