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

class QsofaDraftForm(DraftForm):
    def __init__(self,*args,**kwargs):
        initial=dict(kwargs.get("initial") or {})
        texts={**DEFAULT_TEXTS,**initial.get("calculator_texts",{})}
        super().__init__(*args,**{**kwargs,"initial":initial})
        for key,value in texts.items():
            if key not in DEFAULT_TEXTS:
                continue
            self.fields["text_"+key]=forms.CharField(label=LABELS[key],max_length=2000,initial=value,widget=forms.Textarea(attrs={"rows":3}) if len(value)>100 else forms.TextInput)
    def content_snapshot(self):
        return {"calculator_texts":{key:self.cleaned_data["text_"+key] for key in DEFAULT_TEXTS}}
