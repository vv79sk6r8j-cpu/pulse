from django.apps import apps
from apps.core.sections.models import Section

MODELS = {"calculators":"Calculator","clinical_content":"Article","documents":"Document","pocus":"Protocol","references":"Reference"}

def material_availability(namespace, material_id):
    model = MODELS.get(namespace)
    material = apps.get_model(namespace, model).objects.filter(pk=material_id).first() if model else None
    reasons = []
    def add(code, label, action, role):
        reasons.append(dict(code=code,label=label,action=action,role=role))
    if material is None:
        add("missing","Материал отсутствует","Проверить связь редакции с материалом","Администратор")
    else:
        if not material.published:
            add("draft","Нет опубликованной редакции","Подготовить, валидировать и опубликовать редакцию","Редактор, валидатор и ответственный за публикацию")
        if material.clinical_blocked:
            add("blocked","Клиническая блокировка","Исправить материал, повторно валидировать и снять блокировку при публикации","Редактор, валидатор и сотрудник с правом снятия блокировки")
        if material.visibility == "hidden":
            add("hidden","Материал скрыт","Восстановить административную видимость","Администратор")
        if material.visibility == "archived":
            add("archived","Материал архивирован","Создать новую редакцию на основе архивной, валидировать и восстановить при публикации","Редактор, валидатор и сотрудник с правом восстановления")
        if not Section.objects.filter(key=namespace,enabled=True).exists():
            add("section","Раздел отключён в Core","Включить раздел в Core","Администратор")
        from .editorial import RevisionRecord
        constructor = namespace == "clinical_content" and RevisionRecord.objects.filter(namespace=namespace,material_id=material_id,status="published",snapshot__has_key="clinical_enabled").exists()
        if not material.legacy_key and not constructor:
            add("renderer","Нет поддерживаемого компонента отображения","Подключить компонент отображения","Разработчик")
    return {"available":not reasons,"reasons":reasons,"title":material.title if material else ""}
