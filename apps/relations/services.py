from django.db import transaction
from django.core.exceptions import PermissionDenied, ValidationError
from django.utils import timezone
from .editorial import RevisionRecord, RevisionEvent

S = RevisionRecord.Status
TRANSITIONS = {
    S.DRAFT: {S.REVIEW},
    S.CHANGES: {S.REVIEW},
    S.REVIEW: {S.CHANGES, S.VALIDATED},
    S.VALIDATED: {S.CHANGES},
}
@transaction.atomic
def transition_revision(revision_id, target, actor, notes=""):
    revision = RevisionRecord.objects.select_for_update().get(pk=revision_id)
    if target not in TRANSITIONS.get(revision.status, set()):
        raise ValidationError("Недопустимый переход статуса.")
    if not actor.has_perm("relations.change_revisionrecord"):
        raise PermissionDenied
    if target in (S.REVIEW, S.VALIDATED):
        if target == S.VALIDATED and not actor.has_perm("relations.validate_revisionrecord"):
            raise PermissionDenied
        from apps.calculators.revision_validation import validate_calculator_revision
        validate_calculator_revision(revision)
        if revision.namespace == "documents" and "pdf" in revision.snapshot:
            from apps.documents.revision_pdf import verified_pdf
            verified_pdf(revision.snapshot)
        if revision.namespace == "pocus":
            from apps.pocus.schema import validate_protocol
            protocol = validate_protocol(revision.snapshot.get("protocol"))
            from apps.pocus.docx_templates import variable_report
            template = revision.snapshot.get("pocus_templates", {}).get("filled_docx")
            if template:
                report = variable_report(template, protocol)
                errors = []
                if report["missing"]:
                    errors.append("Отсутствуют переменные: " + ", ".join(report["missing"]))
                if report["unknown"]:
                    errors.append("Неизвестные переменные: " + ", ".join(report["unknown"]))
                if report["malformed"]:
                    errors.append("Некорректный синтаксис переменных DOCX.")
                if errors:
                    raise ValidationError(errors)
        if revision.namespace == "references":
            from apps.references.models import Reference
            if Reference.objects.filter(pk=revision.material_id, slug="icd-10").exists():
                from apps.references.models import ICD10Dataset
                dataset = ICD10Dataset.objects.filter(revision=revision).first()
                if not dataset or not dataset.nodes.exists():
                    raise ValidationError("Сначала импортируйте классификатор МКБ-10.")
                if dataset.import_report.get("source_rights_verified") is not True:
                    raise ValidationError("Не подтверждены права на источник МКБ-10.")
                if dataset.import_report.get("codability_verified") is not True:
                    raise ValidationError("Подтвердите допустимость кодирования МКБ-10.")
            if Reference.objects.filter(pk=revision.material_id, slug="kes").exists():
                from apps.references.models import KESDataset
                dataset = KESDataset.objects.filter(revision=revision).first()
                if not dataset or not dataset.groups.filter(entries__isnull=False).exists():
                    raise ValidationError("Сначала импортируйте КЭС.")
                if not all(dataset.import_report.get(k) is True for k in ("source_verified", "source_rights_verified")):
                    raise ValidationError("Подтвердите источник и права на использование КЭС.")
    if target == S.CHANGES and not notes.strip():
        raise ValidationError("Укажите причину возврата на доработку.")
    if revision.status == S.VALIDATED and target == S.CHANGES:
        revision.reviewer = None
        revision.validated_at = None
        revision.review_notes = ''
    elif target in (S.CHANGES, S.VALIDATED):
        if not actor.has_perm("relations.validate_revisionrecord"):
            raise PermissionDenied
        revision.reviewer = actor
        revision.review_notes = notes
        revision.validated_at = timezone.now() if target == S.VALIDATED else None
    else:
        revision.reviewer = None
        revision.validated_at = None
    previous = revision.status
    revision.status = target
    revision.save()
    RevisionEvent.objects.create(revision=revision, actor=actor, previous_status=previous, new_status=target, comment=notes)
    return revision

@transaction.atomic
def publish_revision(revision_id, actor, *, unblock_reason=None, restore_reason=None):
    from django.apps import apps
    if not actor.has_perm("relations.publish_revisionrecord"):
        raise PermissionDenied
    candidate = RevisionRecord.objects.get(pk=revision_id)
    models = {"calculators":"Calculator","clinical_content":"Article","documents":"Document","pocus":"Protocol","references":"Reference"}
    if candidate.namespace not in models:
        raise ValidationError("Неизвестный тип материала.")
    material = apps.get_model(candidate.namespace, models[candidate.namespace]).objects.select_for_update().get(pk=candidate.material_id)
    revision = RevisionRecord.objects.select_for_update().get(pk=revision_id)
    if unblock_reason is not None:
        if not actor.has_perm("relations.unblock_revisionrecord"):
            raise PermissionDenied
        if not material.clinical_blocked or not unblock_reason.strip():
            raise ValidationError("Требуется причина снятия клинической блокировки.")
    elif material.clinical_blocked:
        raise ValidationError("Материал клинически заблокирован.")
    if restore_reason is not None:
        if not actor.has_perm('relations.restore_archived_material'):
            raise PermissionDenied
        if material.visibility != 'archived' or not restore_reason.strip():
            raise ValidationError('Требуется причина восстановления архивного материала.')
        source = revision.restored_from
        if not source or source.status != S.ARCHIVED or (source.namespace, source.material_id) != (revision.namespace, revision.material_id):
            raise ValidationError('Создайте новую редакцию на основе архивной.')
    if material.visibility == "archived" and restore_reason is None:
        raise ValidationError("Используйте процедуру восстановления архивного материала.")
    if revision.status != S.VALIDATED or not revision.validated_at or not revision.reviewer_id:
        raise ValidationError("Редакция не валидирована.")
    snapshot = revision.snapshot
    if not isinstance(snapshot, dict):
        raise ValidationError("Неподдерживаемый формат редакции.")
    native_pocus = revision.namespace == "pocus"
    if native_pocus:
        from apps.pocus.schema import validate_protocol
        validate_protocol(snapshot.get("protocol"))
        if snapshot.get("protocol", {}).get("import_incomplete") or snapshot.get("import_incomplete"):
            raise ValidationError("Завершите структурирование протокола POCUS.")
    constructor = revision.namespace == "clinical_content" and "clinical_enabled" in snapshot
    from apps.calculators.scale_registry import VERSIONED_KEYS
    versioned_calculator = revision.namespace == "calculators" and material.legacy_key in VERSIONED_KEYS and (material.legacy_key == "qSOFA" or "calculator_artifact" in snapshot or "calculator_texts" in snapshot)
    if versioned_calculator:
        required = {"title", "description", "calculator_texts", "calculator_artifact"}
        optional = {"original_name", "population", "applicability", "sources"}
        if not required.issubset(snapshot) or set(snapshot) - required - optional:
            raise ValidationError("Неполная редакция калькулятора.")
        limits = {"original_name": 250, "population": 2000, "applicability": 4000, "sources": 8000}
        if any(not isinstance(snapshot[key], str) or len(snapshot[key]) > limit
               for key, limit in limits.items() if key in snapshot):
            raise ValidationError("Некорректная паспортная часть калькулятора.")
        from apps.calculators.revision_validation import validate_calculator_revision
        validate_calculator_revision(revision)
    elif revision.namespace == "calculators" and ("calculator_texts" in snapshot or "calculator_artifact" in snapshot):
        raise ValidationError("Версионная сборка этого калькулятора пока не поддерживается.")
    native_kes = revision.namespace == "references" and material.slug == "kes"
    if native_kes:
        from apps.references.models import KESDataset
        dataset = KESDataset.objects.filter(revision=revision, region__enabled=True).first()
        if not dataset or not dataset.groups.exists() or not all(dataset.import_report.get(k) is True for k in ("source_verified", "source_rights_verified")):
            raise ValidationError("КЭС: требуется импорт, активный регион и подтверждение источника и прав.")
    native_icd10 = revision.namespace == "references" and material.slug == "icd-10"
    if native_icd10:
        from apps.references.models import ICD10Dataset
        dataset = ICD10Dataset.objects.filter(revision=revision).first()
        if not dataset or not dataset.nodes.exists() or dataset.import_report.get("source_rights_verified") is not True:
            raise ValidationError("МКБ-10: требуется импорт и подтверждение прав на источник.")
        if dataset.import_report.get("codability_verified") is not True:
            raise ValidationError("МКБ-10: требуется подтверждение допустимости кодирования.")
        if set(snapshot) != {"title", "description"}:
            raise ValidationError("Неполная паспортная часть МКБ-10.")
    native_document = revision.namespace == "documents" and "pdf" in snapshot
    if native_document:
        from apps.documents.revision_pdf import verified_pdf
        verified_pdf(snapshot)
    if constructor:
        from apps.clinical_content.blocks import TheoryBlocks, PassportSourceBlock
        from wagtail import blocks
        if not all(isinstance(snapshot.get(mode+"_enabled"), bool) for mode in ("clinical","study")) or not any(snapshot[mode+"_enabled"] for mode in ("clinical","study")):
            raise ValidationError("Активируйте хотя бы один режим.")
        for mode in ("clinical","study"):
            stream = TheoryBlocks(required=False)
            raw = snapshot.get(mode)
            if not isinstance(raw,list) or (snapshot[mode+"_enabled"] and not raw):
                raise ValidationError("Активный режим должен содержать блоки.")
            stream.clean(stream.to_python(raw))
        sources = blocks.StreamBlock([("source",PassportSourceBlock())],required=False)
        sources.clean(sources.to_python(snapshot.get("sources",[])))
    elif not versioned_calculator and not native_icd10 and not native_document and not native_pocus and not native_kes and (set(snapshot) != {"title","description"} or not material.legacy_key):
        raise ValidationError("Неподдерживаемый формат редакции или отсутствует компонент отображения.")
    material.title = snapshot["title"]
    material.description = snapshot["description"]
    material.published = True
    if unblock_reason is not None:
        material.clinical_blocked = False
    if restore_reason is not None:
        from .editorial import MaterialVisibilityEvent
        archive = MaterialVisibilityEvent.objects.filter(namespace=revision.namespace,material_id=material.pk,new_visibility="archived").order_by("-pk").first()
        material.visibility = "hidden" if archive and archive.previous_visibility == "hidden" else "normal"
        MaterialVisibilityEvent.objects.create(namespace=revision.namespace,material_id=material.pk,actor=actor,previous_visibility="archived",new_visibility=material.visibility,reason=restore_reason)
    material.full_clean()
    material.save()
    for old in RevisionRecord.objects.select_for_update().filter(namespace=revision.namespace, material_id=revision.material_id, status=S.PUBLISHED):
        old.status = S.ARCHIVED
        old.save()
        RevisionEvent.objects.create(revision=old, actor=actor, previous_status=S.PUBLISHED, new_status=S.ARCHIVED, comment="Замена редакцией "+revision.version)
    revision.status = S.PUBLISHED
    revision.published_at = timezone.now()
    revision.save()
    RevisionEvent.objects.create(revision=revision, actor=actor, previous_status=S.VALIDATED, new_status=S.PUBLISHED, comment='; '.join(x for x in (unblock_reason, restore_reason) if x))
    return revision

@transaction.atomic
def create_revision(namespace, material_id, change_kind, actor, snapshot, changelog_internal, changelog_public=""):
    import re
    from django.apps import apps
    if not actor.has_perm("relations.add_revisionrecord"):
        raise PermissionDenied
    if change_kind not in {"major", "minor", "patch"} or not changelog_internal.strip():
        raise ValidationError("Укажите тип и техническое описание изменений.")
    models = {"calculators":"Calculator","clinical_content":"Article","documents":"Document","pocus":"Protocol","references":"Reference"}
    if namespace not in models:
        raise ValidationError("Неизвестный тип материала.")
    apps.get_model(namespace, models[namespace]).objects.select_for_update().get(pk=material_id)
    versions = RevisionRecord.objects.filter(namespace=namespace, material_id=material_id)
    if versions.exclude(status__in=[S.PUBLISHED,S.ARCHIVED,S.BLOCKED]).exists():
        raise ValidationError("У материала уже есть рабочая редакция.")
    numbers = []
    for value in versions.values_list("version", flat=True):
        if not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", value):
            raise ValidationError("Требуется согласование прежней нумерации.")
        numbers.append(tuple(map(int,value.split("."))))
    if not numbers:
        number = (1,0,0)
    else:
        a,b,c = max(numbers)
        number = {"major":(a+1,0,0),"minor":(a,b+1,0),"patch":(a,b,c+1)}[change_kind]
    revision = RevisionRecord.objects.create(namespace=namespace,material_id=material_id,version=".".join(map(str,number)),author=actor,snapshot=snapshot,changelog_internal=changelog_internal,changelog_public=changelog_public)
    RevisionEvent.objects.create(revision=revision, actor=actor, new_status=S.DRAFT, comment=changelog_internal)
    return revision

@transaction.atomic
def restore_revision(revision_id, change_kind, actor, changelog_internal, changelog_public=""):
    from copy import deepcopy
    source = RevisionRecord.objects.get(pk=revision_id)
    if not changelog_internal.strip():
        raise ValidationError("Укажите причину восстановления.")
    if source.status != S.ARCHIVED:
        raise ValidationError("Восстановить можно только архивную редакцию.")
    revision = create_revision(source.namespace, source.material_id, change_kind, actor, deepcopy(source.snapshot), f"Восстановление версии {source.version}. "+changelog_internal, changelog_public)
    revision.restored_from = source
    revision.save(update_fields=["restored_from"])
    if source.namespace == "references":
        from apps.references.models import ICD10Dataset
        if ICD10Dataset.objects.filter(revision=source).exists():
            from apps.references.restore import clone_dataset
            clone_dataset(source, revision)
    return revision

@transaction.atomic
def block_revision(revision_id, actor, reason, *, require_published=False):
    from django.apps import apps
    if not actor.has_perm("relations.block_revisionrecord"):
        raise PermissionDenied
    if not reason.strip():
        raise ValidationError("Укажите причину блокировки.")
    candidate = RevisionRecord.objects.get(pk=revision_id)
    models = {"calculators":"Calculator","clinical_content":"Article","documents":"Document","pocus":"Protocol","references":"Reference"}
    if candidate.namespace not in models:
        raise ValidationError("Неизвестный тип материала.")
    material = apps.get_model(candidate.namespace, models[candidate.namespace]).objects.select_for_update().get(pk=candidate.material_id)
    revision = RevisionRecord.objects.select_for_update().get(pk=revision_id)
    previous = revision.status
    if require_published and previous != S.PUBLISHED:
        raise ValidationError('Опубликованная редакция изменилась. Проверьте материал повторно.')
    if previous == S.BLOCKED:
        raise ValidationError("Редакция уже заблокирована.")
    if previous == S.PUBLISHED:
        material.clinical_blocked = True
        material.save()
    revision.status = S.BLOCKED
    revision.save()
    RevisionEvent.objects.create(revision=revision, actor=actor, previous_status=previous, new_status=S.BLOCKED, comment=reason)
    return revision

@transaction.atomic
def block_legacy_material(namespace, material_id, actor, reason):
    from django.apps import apps
    if not actor.has_perm("relations.block_revisionrecord"):
        raise PermissionDenied
    if not reason.strip():
        raise ValidationError("Укажите причину блокировки.")
    models = {"calculators":"Calculator","clinical_content":"Article","documents":"Document","pocus":"Protocol","references":"Reference"}
    if namespace not in models:
        raise ValidationError("Неизвестный тип материала.")
    material = apps.get_model(namespace, models[namespace]).objects.select_for_update().get(pk=material_id)
    if not material.published or material.clinical_blocked:
        raise ValidationError("Материал не доступен.")
    if RevisionRecord.objects.filter(namespace=namespace, material_id=material_id, status=S.PUBLISHED).exists():
        raise ValidationError("Используйте блокировку опубликованной редакции.")
    from .editorial import MaterialBlockEvent
    material.clinical_blocked = True
    material.save()
    MaterialBlockEvent.objects.create(namespace=namespace, material_id=material_id, actor=actor, reason=reason)
    return material


@transaction.atomic
def set_material_visibility(namespace, material_id, target, actor, reason):
    from django.apps import apps
    from .availability import MODELS
    from .editorial import MaterialVisibilityEvent
    if not actor.has_perm("relations.manage_material_visibility"):
        raise PermissionDenied
    if namespace not in MODELS or target not in ("normal","hidden") or not reason.strip():
        raise ValidationError("Укажите допустимое действие и причину.")
    material = apps.get_model(namespace,MODELS[namespace]).objects.select_for_update().get(pk=material_id)
    previous = material.visibility
    if previous not in ("normal","hidden") or previous == target:
        raise ValidationError("Недопустимое изменение видимости.")
    material.visibility = target
    material.save(update_fields=["visibility"])
    MaterialVisibilityEvent.objects.create(namespace=namespace,material_id=material_id,actor=actor,previous_visibility=previous,new_visibility=target,reason=reason)
    return material


@transaction.atomic
def archive_material(namespace, material_id, actor, reason):
    from django.apps import apps
    from .availability import MODELS
    from .editorial import MaterialVisibilityEvent
    if not actor.has_perm("relations.archive_material"):
        raise PermissionDenied
    if namespace not in MODELS or not reason.strip():
        raise ValidationError("Укажите причину архивирования.")
    material = apps.get_model(namespace,MODELS[namespace]).objects.select_for_update().get(pk=material_id)
    if material.visibility == "archived":
        raise ValidationError("Материал уже архивирован.")
    revisions = RevisionRecord.objects.select_for_update().filter(namespace=namespace,material_id=material_id)
    if revisions.exclude(status__in=[S.PUBLISHED,S.ARCHIVED,S.BLOCKED]).exists():
        raise ValidationError("Сначала завершите работу над текущей редакцией.")
    current = revisions.filter(status=S.PUBLISHED).first()
    if not current and not revisions.filter(status=S.ARCHIVED).exists():
        raise ValidationError("Нет архивируемой редакции. Сначала перенесите материал в систему редакций.")
    if current:
        current.status = S.ARCHIVED
        current.save()
        RevisionEvent.objects.create(revision=current,actor=actor,previous_status=S.PUBLISHED,new_status=S.ARCHIVED,comment=reason)
    previous = material.visibility
    material.visibility = "archived"
    material.save(update_fields=["visibility"])
    MaterialVisibilityEvent.objects.create(namespace=namespace,material_id=material_id,actor=actor,previous_visibility=previous,new_visibility="archived",reason=reason)
    return material


@transaction.atomic
def edit_revision(revision_id, actor, snapshot, changelog_internal, changelog_public=""):
    if not actor.has_perm("relations.change_revisionrecord"):
        raise PermissionDenied
    revision = RevisionRecord.objects.select_for_update().get(pk=revision_id)
    if revision.status not in (S.DRAFT,S.CHANGES):
        raise ValidationError("Редактирование этой редакции запрещено.")
    if not changelog_internal.strip() or not snapshot.get("title","").strip() or len(snapshot["title"]) > 250:
        raise ValidationError("Укажите название и техническое описание изменений.")
    if revision.namespace == "calculators":
        from apps.calculators.models import Calculator
        if Calculator.objects.filter(pk=revision.material_id, legacy_key="qSOFA").exists():
            from apps.calculators.source_drafts import guard_source_edit
            snapshot = guard_source_edit(revision.snapshot, snapshot)
    revision.snapshot = snapshot
    revision.changelog_internal = changelog_internal
    revision.changelog_public = changelog_public
    revision.save()
    return revision


@transaction.atomic
def edit_review_changelog(revision_id, actor, internal, public, expected_updated_at):
    import json
    if not actor.has_perms(("relations.change_revisionrecord","relations.validate_revisionrecord")):
        raise PermissionDenied
    revision = RevisionRecord.objects.select_for_update().get(pk=revision_id)
    if revision.status not in (S.REVIEW,S.VALIDATED):
        raise ValidationError("Описание изменений этой редакции недоступно для редактирования.")
    if revision.updated_at.isoformat() != expected_updated_at:
        raise ValidationError("Редакция изменилась. Откройте форму повторно.")
    if not internal.strip():
        raise ValidationError("Техническое описание обязательно.")
    before = {"internal":revision.changelog_internal,"public":revision.changelog_public}
    after = {"internal":internal,"public":public}
    if before != after:
        revision.changelog_internal = internal
        revision.changelog_public = public
        revision.save(update_fields=["changelog_internal","changelog_public","updated_at"])
        RevisionEvent.objects.create(revision=revision,actor=actor,previous_status=revision.status,new_status=revision.status,comment="Изменение changelog: "+json.dumps({"before":before,"after":after},ensure_ascii=False))
    return revision


@transaction.atomic
def create_material(namespace, slug, actor, snapshot, changelog_internal, changelog_public=""):
    from django.apps import apps
    from django.db import IntegrityError
    from .availability import MODELS
    if namespace not in MODELS:
        raise ValidationError("Неизвестный тип материала.")
    model = apps.get_model(namespace,MODELS[namespace])
    if not actor.has_perms((f"{namespace}.add_{model._meta.model_name}","relations.add_revisionrecord")):
        raise PermissionDenied
    material = model(slug=slug,title=snapshot["title"],description=snapshot.get("description",""),published=False)
    material.full_clean()
    try:
        with transaction.atomic():
            material.save()
    except IntegrityError as exc:
        raise ValidationError("Не удалось создать материал: проверьте уникальность адреса.") from exc
    revision = create_revision(namespace,material.pk,"patch",actor,snapshot,changelog_internal,changelog_public)
    return material, revision
