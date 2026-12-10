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
        native_kes = namespace == "references" and material.slug == "kes"
        if native_kes:
            from apps.references.models import KESDataset
            if not KESDataset.objects.filter(revision__namespace=namespace,
                    revision__material_id=material_id, revision__status="published",
                    region__enabled=True, import_report__source_verified=True,
                    import_report__source_rights_verified=True).exists():
                add("kes_dataset", "Нет доступного проверенного набора КЭС",
                    "Проверить публикацию редакции, подтверждение источника и прав, доступность региона",
                    "Редактор, валидатор и администратор")
        native_icd10 = namespace == "references" and material.slug == "icd-10"
        if native_icd10:
            from apps.references.models import ICD10Dataset
            if not ICD10Dataset.objects.filter(revision__namespace=namespace,
                    revision__material_id=material_id, revision__status="published",
                    import_report__source_rights_verified=True, nodes__isnull=False).exists():
                add("icd10_dataset", "Нет доступного проверенного набора МКБ-10",
                    "Проверить опубликованную редакцию и права на источник", "Редактор и валидатор")
        published = RevisionRecord.objects.filter(namespace=namespace, material_id=material_id,
                                                  status="published").first()
        snapshot = published.snapshot if published and isinstance(published.snapshot, dict) else {}
        if namespace == "calculators" and published:
            from apps.calculators.scale_registry import VERSIONED_KEYS
            from apps.calculators.artifacts import resolve_revision_artifact
            from django.core.exceptions import ValidationError
            if material.legacy_key in VERSIONED_KEYS and (
                material.legacy_key == "qSOFA" or
                any(key in snapshot for key in ("calculator_artifact", "calculator_texts", "calculator_source_draft"))
            ):
                try:
                    if "calculator_source_draft" in snapshot:
                        raise ValidationError("Исходник не собран")
                    resolve_revision_artifact(published)
                except ValidationError:
                    add("calculator_artifact", "Нет зарегистрированной сборки редакции",
                        "Подготовить проверенную сборку и повторно валидировать редакцию",
                        "Разработчик и валидатор")
        native_pdf = namespace == "documents" and "pdf" in snapshot
        native_pocus = namespace == "pocus" and "protocol" in snapshot
        if native_pdf:
            from apps.documents.revision_pdf import verified_pdf
            from django.core.exceptions import ValidationError
            try:
                verified_pdf(snapshot)
            except ValidationError:
                add("pdf_invalid", "PDF редакции отсутствует или повреждён",
                    "Подготовить исправленную редакцию документа", "Редактор")
        if native_pocus:
            from apps.pocus.schema import validate_protocol
            from django.core.exceptions import ValidationError
            try:
                protocol = validate_protocol(snapshot["protocol"])
                if protocol.get("import_incomplete") or snapshot.get("import_incomplete"):
                    raise ValidationError("Неполный протокол")
            except ValidationError:
                add("pocus_invalid", "Протокол POCUS неполный или некорректный",
                    "Исправить структуру протокола и повторно валидировать", "Редактор и валидатор")
        if not material.legacy_key and not constructor and not native_kes and not native_icd10 and not native_pdf and not native_pocus:
            add("renderer","Нет поддерживаемого компонента отображения","Подключить компонент отображения","Разработчик")
    return {"available":not reasons,"reasons":reasons,"title":material.title if material else ""}
