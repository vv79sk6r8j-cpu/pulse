from django.contrib.auth.decorators import permission_required
from django.contrib import messages
from django.shortcuts import render
from django.http import Http404, HttpResponseForbidden
from .editorial import RevisionRecord
from .comparison import compare_revisions

@permission_required("relations.view_revisionrecord", raise_exception=True)
def compare_view(request, namespace, material_id):
    revisions = list(RevisionRecord.objects.filter(namespace=namespace,material_id=material_id).order_by("-created_at","-pk"))
    if not revisions:
        raise Http404
    default_left = next((r for r in revisions if r.status == "published"), revisions[-1])
    default_right = revisions[0]
    by_id = {str(r.pk):r for r in revisions}
    left = by_id.get(request.GET.get("left",str(default_left.pk)))
    right = by_id.get(request.GET.get("right",str(default_right.pk)))
    if left is None or right is None:
        raise Http404
    result = compare_revisions(left.pk,right.pk,request.user)
    mode = request.GET.get("mode", "parallel")
    if mode not in ("parallel", "unified"):
        mode = "parallel"
    return render(request,"relations/compare.html",{"revisions":revisions,"left":left,"right":right,"result":result,"mode":mode})

from django.core.exceptions import ValidationError, PermissionDenied
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_http_methods
from .services import transition_revision
from .editorial import RevisionEvent
from .availability import material_availability

@permission_required(("relations.view_revisionrecord","relations.change_revisionrecord"), raise_exception=True)
@require_http_methods(["GET","POST"])
def review_view(request, revision_id):
    revision = get_object_or_404(RevisionRecord, pk=revision_id)
    material_type = MATERIAL_TYPES.get(revision.namespace)
    if not material_type or not request.user.has_perm(f"{revision.namespace}.view_{material_type[0].lower()}"):
        raise PermissionDenied
    can_validate = request.user.has_perm("relations.validate_revisionrecord")
    if not can_validate and revision.status not in ("validated", "changes"):
        return HttpResponseForbidden()
    error = ""
    if request.method == "POST":
        target = request.POST.get("decision")
        if target not in ("validated","validated_publish","changes") or (not can_validate and (target != "changes" or revision.status != "validated")):
            return HttpResponseForbidden()
        auto_publish = target == "validated_publish"
        if auto_publish and not request.user.has_perm("relations.publish_revisionrecord"):
            return HttpResponseForbidden()
        try:
            from django.db import transaction
            with transaction.atomic():
                if auto_publish:
                    material = apps.get_model(revision.namespace, material_type[0]).objects.select_for_update().get(pk=revision.material_id)
                    if material.clinical_blocked or material.visibility == "archived":
                        raise ValidationError("Для заблокированного или архивного материала используйте специальную процедуру публикации.")
                    target = "validated"
                transition_revision(revision.pk,target,request.user,request.POST.get("notes","").strip())
                if auto_publish:
                    publish_revision(revision.pk, request.user)
        except ValidationError as exc:
            error = "; ".join(exc.messages)
        else:
            if auto_publish:
                messages.success(request, "Редакция валидирована и опубликована.")
                return redirect("pulse_material_card", namespace=revision.namespace, material_id=revision.material_id)
            messages.success(request, "Решение по валидации сохранено.")
            return redirect("pulse_revision_review",revision_id=revision.pk)
    return render(request,"relations/review.html",{"revision":revision,"can_validate":can_validate,"error":error,"notes":request.POST.get("notes",""),"availability":material_availability(revision.namespace,revision.material_id),"events":RevisionEvent.objects.filter(revision=revision)})

from django.apps import apps
from django.db.models import Max, Q

MATERIAL_TYPES = {"calculators":("Calculator","Шкалы и расчёты"),"clinical_content":("Article","Теория"),"documents":("Document","Документы"),"pocus":("Protocol","POCUS"),"references":("Reference","Справочники")}

@permission_required(("relations.view_revisionrecord","relations.change_revisionrecord","relations.validate_revisionrecord"), raise_exception=True)
@require_http_methods(["GET"])
def review_queue(request):
    requested = request.GET.getlist("status")
    allowed = set(RevisionRecord.Status.values)
    selected_statuses = [key for key in RevisionRecord.Status.values if key in requested]
    if not requested and "filters" not in request.GET:
        selected_statuses = ["review"]
    elif "all" in requested or len(selected_statuses) == len(allowed):
        selected_statuses = []
    namespaces = [key for key in MATERIAL_TYPES if key in request.GET.getlist("namespace")]
    visible_namespaces = [key for key, (model, _) in MATERIAL_TYPES.items()
                          if request.user.has_perm(f"{key}.view_{model.lower()}")]
    visible_types = {key: MATERIAL_TYPES[key] for key in visible_namespaces}
    visible = RevisionRecord.objects.filter(namespace__in=visible_namespaces)
    qs = visible.select_related("author","reviewer")
    if selected_statuses:
        qs = qs.filter(status__in=selected_statuses)
    if namespaces:
        qs = qs.filter(namespace__in=namespaces)
    qs = qs.annotate(submitted=Max("events__created_at",filter=Q(events__new_status="review"))).order_by("-submitted","-pk")
    from django.core.paginator import Paginator
    page = Paginator(qs,30).get_page(request.GET.get("page"))
    titles = {}
    for key,(model,label) in MATERIAL_TYPES.items():
        ids = [r.material_id for r in page if r.namespace == key]
        titles[key] = dict(apps.get_model(key,model).objects.filter(pk__in=ids).values_list("pk","title"))
    for r in page:
        r.material_title = r.snapshot.get("title") or titles.get(r.namespace,{}).get(r.material_id) or str(r)
        r.material_type = MATERIAL_TYPES.get(r.namespace,("",r.namespace))[1]
    return render(request,"relations/queue.html",{"page":page,"selected_statuses":selected_statuses,"namespaces":namespaces,"types":visible_types,"statuses":RevisionRecord.Status.choices,"pending":visible.filter(status="review").count()})


from .services import block_revision, block_legacy_material

@permission_required(("relations.view_revisionrecord","relations.block_revisionrecord"), raise_exception=True)
@require_http_methods(["GET","POST"])
def block_view(request, namespace, material_id):
    if namespace not in MATERIAL_TYPES:
        raise Http404
    material = get_object_or_404(apps.get_model(namespace,MATERIAL_TYPES[namespace][0]),pk=material_id)
    revision = RevisionRecord.objects.filter(namespace=namespace,material_id=material_id,status="published").first()
    error = ""
    if request.method == "POST":
        reason = request.POST.get("reason","").strip()
        try:
            # Bind confirmation to the published revision displayed on GET.
            expected = str(revision.pk) if revision else "legacy"
            if request.POST.get("expected") != expected:
                raise ValidationError("Опубликованная редакция изменилась. Проверьте материал повторно.")
            if revision:
                block_revision(revision.pk,request.user,reason,require_published=True)
            else:
                block_legacy_material(namespace,material_id,request.user,reason)
        except ValidationError as exc:
            error = "; ".join(exc.messages)
        except PermissionDenied:
            return HttpResponseForbidden()
        else:
            messages.success(request, "Клиническая блокировка установлена.")
            return redirect("pulse_material_block",namespace=namespace,material_id=material_id)
    return render(request,"relations/block.html",{"material":material,"revision":revision,"error":error,"availability":material_availability(namespace,material_id),"expected":str(revision.pk) if revision else "legacy"})


from .services import publish_revision

@permission_required(("relations.view_revisionrecord","relations.publish_revisionrecord","relations.unblock_revisionrecord"), raise_exception=True)
@require_http_methods(["GET","POST"])
def unblock_view(request, revision_id):
    revision = get_object_or_404(RevisionRecord,pk=revision_id)
    if revision.namespace not in MATERIAL_TYPES:
        raise Http404
    material = get_object_or_404(apps.get_model(revision.namespace,MATERIAL_TYPES[revision.namespace][0]),pk=revision.material_id)
    error = ""
    if request.method == "POST":
        try:
            publish_revision(revision.pk,request.user,unblock_reason=request.POST.get("reason","").strip())
        except ValidationError as exc:
            error = "; ".join(exc.messages)
        except PermissionDenied:
            return HttpResponseForbidden()
        else:
            messages.success(request, "Клиническая блокировка снята.")
            return redirect("pulse_material_unblock",revision_id=revision.pk)
    return render(request,"relations/unblock.html",{"revision":revision,"material":material,"error":error,"availability":material_availability(revision.namespace,revision.material_id)})


from .services import set_material_visibility
from .editorial import MaterialVisibilityEvent

@permission_required("relations.manage_material_visibility", raise_exception=True)
@require_http_methods(["GET","POST"])
def visibility_view(request, namespace, material_id):
    if namespace not in MATERIAL_TYPES:
        raise Http404
    material = get_object_or_404(apps.get_model(namespace,MATERIAL_TYPES[namespace][0]),pk=material_id)
    error = ""
    if request.method == "POST":
        try:
            set_material_visibility(namespace,material_id,request.POST.get("target"),request.user,request.POST.get("reason","").strip())
        except ValidationError as exc:
            error = "; ".join(exc.messages)
        else:
            messages.success(request, "Видимость материала изменена.")
            return redirect("pulse_material_visibility",namespace=namespace,material_id=material_id)
    return render(request,"relations/visibility.html",{"material":material,"error":error,"availability":material_availability(namespace,material_id),"events":MaterialVisibilityEvent.objects.filter(namespace=namespace,material_id=material_id).order_by("-created_at","-pk")})


from .services import archive_material

@permission_required("relations.archive_material", raise_exception=True)
@require_http_methods(["GET","POST"])
def archive_view(request, namespace, material_id):
    if namespace not in MATERIAL_TYPES:
        raise Http404
    material = get_object_or_404(apps.get_model(namespace,MATERIAL_TYPES[namespace][0]),pk=material_id)
    error = ""
    if request.method == "POST":
        try:
            archive_material(namespace,material_id,request.user,request.POST.get("reason","").strip())
        except ValidationError as exc:
            error = "; ".join(exc.messages)
        else:
            messages.success(request, "Материал архивирован.")
            return redirect("pulse_material_archive",namespace=namespace,material_id=material_id)
    return render(request,"relations/archive.html",{"namespace":namespace,"material":material,"error":error,"availability":material_availability(namespace,material_id)})


from .services import restore_revision

@permission_required(("relations.view_revisionrecord","relations.add_revisionrecord"), raise_exception=True)
@require_http_methods(["GET","POST"])
def restore_view(request, namespace, material_id):
    if namespace not in MATERIAL_TYPES:
        raise Http404
    material = get_object_or_404(apps.get_model(namespace,MATERIAL_TYPES[namespace][0]),pk=material_id)
    sources = RevisionRecord.objects.filter(namespace=namespace,material_id=material_id,status="archived").order_by("-created_at","-pk")
    error = ""
    if request.method == "POST":
        source_id = request.POST.get("source","")
        if not source_id.isdecimal():
            raise Http404
        source = get_object_or_404(sources,pk=source_id)
        try:
            revision = restore_revision(source.pk,request.POST.get("kind"),request.user,request.POST.get("reason","").strip(),request.POST.get("public","").strip())
        except ValidationError as exc:
            error = "; ".join(exc.messages)
        else:
            messages.success(request, "Создана редакция на основе выбранной версии.")
            return redirect("pulse_revision_compare",namespace=namespace,material_id=material_id)
    return render(request,"relations/restore.html",{"material":material,"sources":sources,"error":error,"availability":material_availability(namespace,material_id)})

@permission_required(("relations.view_revisionrecord","relations.publish_revisionrecord","relations.restore_archived_material"), raise_exception=True)
@require_http_methods(["GET","POST"])
def restore_publish_view(request, revision_id):
    revision = get_object_or_404(RevisionRecord,pk=revision_id)
    if revision.namespace not in MATERIAL_TYPES:
        raise Http404
    material = get_object_or_404(apps.get_model(revision.namespace,MATERIAL_TYPES[revision.namespace][0]),pk=revision.material_id)
    error = ""
    if request.method == "POST":
        try:
            publish_revision(revision.pk,request.user,restore_reason=request.POST.get("reason","").strip(),unblock_reason=request.POST.get("unblock_reason","").strip() if material.clinical_blocked else None)
        except ValidationError as exc:
            error = "; ".join(exc.messages)
        except PermissionDenied:
            return HttpResponseForbidden()
        else:
            messages.success(request, "Восстановление опубликованной версии выполнено.")
            return redirect("pulse_restore_publish",revision_id=revision.pk)
    return render(request,"relations/restore_publish.html",{"material":material,"revision":revision,"error":error,"availability":material_availability(revision.namespace,revision.material_id)})


@permission_required("relations.view_revisionrecord", raise_exception=True)
@require_http_methods(["GET"])
def material_card(request, namespace, material_id):
    if namespace not in MATERIAL_TYPES:
        raise Http404
    material = get_object_or_404(apps.get_model(namespace,MATERIAL_TYPES[namespace][0]),pk=material_id)
    revisions = RevisionRecord.objects.filter(namespace=namespace,material_id=material_id).select_related("author","reviewer").order_by("-created_at","-pk")
    from .link_admin import link_rows
    return render(request,"relations/material_card.html",{"links":link_rows(namespace,material),"namespace":namespace,"material":material,"revisions":revisions,"availability":material_availability(namespace,material_id),"has_archive":revisions.filter(status="archived").exists(),"has_working":revisions.exclude(status__in=["published","archived","blocked"]).exists(),"can_archive":revisions.filter(status__in=["published","archived"]).exists()})


from .services import edit_revision, create_revision
from django import forms

class DraftForm(forms.Form):
    title = forms.CharField(label="Название",max_length=250)
    description = forms.CharField(label="Описание",required=False,widget=forms.Textarea)
    search_keywords = forms.CharField(label="Поисковые ключевые слова и синонимы", required=False, max_length=2000, help_text="Через запятую: сокращения, альтернативные названия и клинические ситуации.")
    changelog_internal = forms.CharField(label="Техническое описание изменений",widget=forms.Textarea)
    changelog_public = forms.CharField(label="Публичное описание изменений",required=False,widget=forms.Textarea)

class DocumentDraftForm(DraftForm):
    pdf_upload = forms.FileField(label="PDF документа", required=False,
        widget=forms.ClearableFileInput(attrs={"accept": "application/pdf,.pdf"}),
        help_text="До 10 МБ. Без нового файла сохраняется PDF текущей редакции.")

    def clean_pdf_upload(self):
        from apps.documents.revision_pdf import snapshot_from_upload
        upload = self.cleaned_data.get("pdf_upload")
        return snapshot_from_upload(upload) if upload else self.initial.get("pdf")

    def content_snapshot(self):
        pdf = self.cleaned_data.get("pdf_upload")
        return {"pdf": pdf} if pdf else {}


class PocusDraftForm(DraftForm):
    protocol = forms.JSONField(label="Структура протокола POCUS", widget=forms.Textarea(attrs={"rows": 24}))

    filled_docx = forms.FileField(label="Шаблон заполненного акта (DOCX)", required=False)
    blank_docx = forms.FileField(label="Пустой бланк (DOCX)", required=False)

    def clean(self):
        data = super().clean()
        from apps.pocus.docx_templates import validate_upload
        templates = dict(self.initial.get("pocus_templates", {}))
        for field in ("filled_docx", "blank_docx"):
            if data.get(field):
                try:
                    templates[field] = validate_upload(data[field])
                except ValidationError as exc:
                    self.add_error(field, exc)
        data["pocus_templates"] = templates
        return data

    def clean_protocol(self):
        from apps.pocus.schema import validate_protocol
        return validate_protocol(self.cleaned_data["protocol"])

    def content_snapshot(self):
        return {"protocol": self.cleaned_data["protocol"], "pocus_templates": self.cleaned_data["pocus_templates"]}


from wagtail.blocks import BlockField
from apps.clinical_content.blocks import TheoryBlocks, PassportSourceBlock
from wagtail import blocks


class TheoryDraftForm(DraftForm):
    material_type = forms.ChoiceField(label="Тип материала", choices=[("article","Образовательная статья"),("cr","Клинические рекомендации"),("mr","Методические рекомендации"),("algorithm","Алгоритм"),("other","Другое")])
    categories = forms.CharField(label="Категории (через запятую)", required=False)
    tags = forms.CharField(label="Теги (через запятую)", required=False)
    population = forms.CharField(label="Популяция пациентов", required=False)
    applicability = forms.CharField(label="Ограничения применимости", required=False, widget=forms.Textarea)
    sources = BlockField(block=blocks.StreamBlock([("source", PassportSourceBlock())], required=False))
    clinical_enabled = forms.BooleanField(label="Клинический режим активен", required=False)
    clinical = BlockField(block=TheoryBlocks(required=False))
    study_enabled = forms.BooleanField(label="Режим изучения активен", required=False)
    study = BlockField(block=TheoryBlocks(required=False))

    def __init__(self, *args, **kwargs):
        initial = dict(kwargs.get("initial") or {})
        initial.setdefault("material_type", "article")
        initial.setdefault("clinical_enabled", True)
        initial.setdefault("study_enabled", True)
        super().__init__(*args, **{**kwargs, "initial": initial})
        for key in ("clinical", "study", "sources"):
            self.initial[key] = self.fields[key].block.to_python(initial.get(key, []))

    def clean(self):
        data = super().clean()
        if self.data.get("action") == "review" and not (data.get("clinical_enabled") or data.get("study_enabled")):
            raise ValidationError("Активируйте хотя бы один режим перед отправкой на валидацию.")
        return data

    def content_snapshot(self):
        return {key: self.cleaned_data[key] for key in ("material_type", "clinical_enabled", "study_enabled", "categories", "tags", "population", "applicability")} | {
            key: self.fields[key].block.get_prep_value(self.cleaned_data[key]) for key in ("clinical", "study", "sources")
        }


@permission_required(("relations.view_revisionrecord","relations.change_revisionrecord"), raise_exception=True)
@require_http_methods(["GET","POST"])
def draft_edit_view(request, revision_id):
    revision = get_object_or_404(RevisionRecord,pk=revision_id)
    if revision.status not in ("draft","changes"):
        return HttpResponseForbidden()
    from apps.calculators.editor import QsofaDraftForm, ScaleDraftForm
    from apps.calculators.scale_registry import SCALE_KEYS, SOURCE_PATHS
    from apps.calculators.models import Calculator, CandidateBuildRequest
    is_qsofa = revision.namespace == "calculators" and Calculator.objects.filter(pk=revision.material_id,legacy_key="qSOFA").exists()
    is_scale = revision.namespace == "calculators" and Calculator.objects.filter(pk=revision.material_id, legacy_key__in=SCALE_KEYS).exists()
    if (is_qsofa or is_scale) and request.method == "POST" and request.POST.get("action") in ("candidate_status", "candidate_import"):
        import os
        from django.conf import settings
        from django.core.exceptions import PermissionDenied
        from apps.calculators.candidate_status import find_candidate_run, import_completed_candidate
        from apps.calculators.source_build_request import source_build_request
        if not request.user.has_perm("calculators.change_calculator"):
            raise PermissionDenied
        if not getattr(settings, "CALCULATOR_CANDIDATE_ATTACHMENT_ENABLED", False):
            return HttpResponseForbidden("Импорт кандидатов пока отключён.")
        try:
            token = os.environ.get("PULSE_IMPORT_TOKEN", "")
            saved = CandidateBuildRequest.objects.filter(revision=revision).first()
            current = source_build_request(revision)
            if not saved or saved.source_sha256 != current["source_sha256"]:
                raise ValidationError("Нет запроса для текущего исходника.")
            status = find_candidate_run(saved.request_id, token, current["calculator"])
            if status is None:
                raise ValidationError("Запуск ещё не появился в GitHub Actions.")
            run_id = status["run_id"]
            if request.POST["action"] == "candidate_import":
                identity = import_completed_candidate(revision.pk, run_id, token)
                if not CandidateBuildRequest.objects.filter(pk=saved.pk, request_id=saved.request_id).update(candidate_identity=identity):
                    raise ValidationError("Запрос сборки был заменён.")
                messages.success(request, "Кандидат импортирован. Доступна привязка сборки.")
            else:
                messages.info(request, "Сборка " + str(run_id) + ": " + str(status["status"]) + " / " + str(status["conclusion"] or "—"))
        except ValidationError as exc:
            messages.error(request, "; ".join(exc.messages))
        return redirect("pulse_draft_edit", revision_id=revision.pk)
    if (is_qsofa or is_scale) and request.method == "POST" and request.POST.get("action") == "dispatch_candidate":
        import os
        from django.conf import settings
        from django.core.exceptions import PermissionDenied
        from apps.calculators.candidate_dispatch import dispatch_candidate
        if not request.user.has_perm("calculators.change_calculator"):
            raise PermissionDenied
        if not getattr(settings, "CALCULATOR_CANDIDATE_DISPATCH_ENABLED", False):
            return HttpResponseForbidden("Запуск сборок пока отключён.")
        try:
            import uuid
            from apps.calculators.source_build_request import source_build_request
            request_id = uuid.uuid4().hex
            source = source_build_request(revision)
            CandidateBuildRequest.objects.update_or_create(revision=revision, defaults={"request_id": request_id, "source_sha256": source["source_sha256"], "candidate_identity": ""})
            digest = dispatch_candidate(revision, os.environ.get("PULSE_DISPATCH_TOKEN", ""), request_id=request_id)
        except ValidationError as exc:
            messages.error(request, "; ".join(exc.messages))
        else:
            messages.success(request, "GitHub принял запрос сборки исходника " + digest[:12] + ". Результат ещё не проверен.")
        return redirect("pulse_draft_edit", revision_id=revision.pk)
    if (is_qsofa or is_scale) and request.method == "POST" and request.POST.get("action") == "attach_candidate":
        from django.conf import settings
        from django.core.exceptions import PermissionDenied
        from apps.calculators.candidate_registration import attach_staged_candidate
        if not request.user.has_perm("calculators.change_calculator"):
            raise PermissionDenied
        if not getattr(settings, "CALCULATOR_CANDIDATE_ATTACHMENT_ENABLED", False):
            return HttpResponseForbidden("Привязка кандидатов пока отключена.")
        try:
            from apps.calculators.source_build_request import source_build_request
            saved = CandidateBuildRequest.objects.filter(revision=revision).first()
            if not saved or not saved.candidate_identity or saved.source_sha256 != source_build_request(revision)["source_sha256"]:
                raise ValidationError("Импортируйте сборку текущего исходника.")
            attach_staged_candidate(revision.pk, saved.candidate_identity, request.user)
            CandidateBuildRequest.objects.filter(pk=saved.pk, request_id=saved.request_id).delete()
        except ValidationError as exc:
            messages.error(request, "; ".join(exc.messages))
        return redirect("pulse_draft_edit", revision_id=revision.pk)
    form_class = TheoryDraftForm if revision.namespace == "clinical_content" else DocumentDraftForm if revision.namespace == "documents" else PocusDraftForm if revision.namespace == "pocus" else QsofaDraftForm if is_qsofa else ScaleDraftForm if is_scale else DraftForm
    form = form_class(request.POST if request.method == "POST" else None,files=request.FILES if request.method == "POST" else None,initial={**revision.snapshot,"changelog_internal":revision.changelog_internal,"changelog_public":revision.changelog_public}, **({"material_id": revision.material_id} if is_qsofa or is_scale else {}))
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        try:
            from django.db import transaction
            with transaction.atomic():
                snapshot = {**revision.snapshot,"title":data["title"],"description":data["description"],"search_keywords":data["search_keywords"],**(form.content_snapshot() if isinstance(form,(TheoryDraftForm,DocumentDraftForm,PocusDraftForm,QsofaDraftForm,ScaleDraftForm)) else {})}
                action = request.POST.get("action","save")
                if action.startswith("transfer:"):
                    from apps.clinical_content.mode_copy import transfer_blocks
                    if not isinstance(form, TheoryDraftForm):
                        raise ValidationError("Недопустимое действие.")
                    parts = action.split(":")
                    if len(parts) != 4 or parts[2] not in ("copy","move","replace") or (parts[3] != "all" and not parts[3].isdigit()):
                        raise ValidationError("Недопустимое действие.")
                    source = parts[1]
                    snapshot = transfer_blocks(snapshot,source,"study" if source == "clinical" else "clinical",index=None if parts[3]=="all" else int(parts[3]),move=parts[2]=="move",replace=parts[2]=="replace")
                edit_revision(revision.pk,request.user,snapshot,data["changelog_internal"],data["changelog_public"])
                if request.POST.get("action") == "review":
                    transition_revision(revision.pk,"review",request.user)
        except ValidationError as exc:
            form.add_error(None,exc)
        else:
            if request.POST.get("action","").startswith("transfer:"):
                messages.success(request, "Перенос содержимого сохранён в черновике.")
                return redirect("pulse_draft_edit",revision_id=revision.pk)
            messages.success(request, "Черновик отправлен на валидацию." if request.POST.get("action") == "review" else "Черновик сохранён.")
            return redirect("pulse_material_card",namespace=revision.namespace,material_id=revision.material_id)
    pocus_report = None
    pocus_variables = None
    pocus_preview = None
    if isinstance(form, PocusDraftForm):
        from apps.pocus.docx_templates import variable_report, variable_catalog
        template = revision.snapshot.get("pocus_templates", {}).get("filled_docx")
        protocol = revision.snapshot.get("protocol")
        if protocol:
            pocus_variables = variable_catalog(protocol)
        if template and protocol:
            pocus_report = variable_report(template, protocol)
            if not (pocus_report['missing'] or pocus_report['unknown'] or pocus_report['malformed']):
                import base64, io, zipfile
                with zipfile.ZipFile(io.BytesIO(base64.b64decode(template['data']))) as archive:
                    parts = [[name, base64.b64encode(archive.read(name)).decode('ascii')] for name in archive.namelist()]
                values = {key: 'Тестовое значение' for group in pocus_variables.values() for key in group}
                values.update(patient_name='Тестовый пациент', doctor_name='Тестовый врач', study_date='01.12.2026', conclusion='Демонстрационное заключение. Не для клинического применения.')
                pocus_preview = {'parts': parts, 'values': values}
    source_example = None
    verified_source = False
    candidate_enabled = False
    dispatch_enabled = False
    if is_qsofa or is_scale:
        from pathlib import Path
        from django.conf import settings
        from apps.calculators.artifacts import resolve_revision_artifact
        import hashlib
        dispatch_enabled = (is_qsofa or is_scale) and getattr(settings, "CALCULATOR_CANDIDATE_DISPATCH_ENABLED", False) and request.user.has_perm("calculators.change_calculator") and bool(revision.snapshot.get("calculator_source_draft"))
        candidate_enabled = (is_qsofa or is_scale) and getattr(settings, "CALCULATOR_CANDIDATE_ATTACHMENT_ENABLED", False) and request.user.has_perm("calculators.change_calculator")
        try:
            artifact = resolve_revision_artifact(revision)
            if artifact.source_text and hashlib.sha256(artifact.source_text.encode("utf-8")).hexdigest() == artifact.source_sha256:
                source_example = artifact.source_text
                verified_source = True
        except ValidationError:
            pass
        try:
            if source_example is None:
                source_example = (Path(settings.BASE_DIR) / SOURCE_PATHS[Calculator.objects.get(pk=revision.material_id).legacy_key]).read_text(encoding="utf-8")
        except OSError:
            pass
    return render(request,"relations/draft_edit.html",{"revision":revision,"form":form,"theory":isinstance(form,TheoryDraftForm),"pocus_report":pocus_report,"pocus_variables":pocus_variables,"pocus_preview":pocus_preview,"calculator_preview":is_qsofa or is_scale,"source_example":source_example,"verified_source":verified_source,"candidate_enabled":candidate_enabled,"dispatch_enabled":dispatch_enabled,"candidate_ready":(is_qsofa or is_scale) and CandidateBuildRequest.objects.filter(revision=revision).exclude(candidate_identity="").exists()})

@permission_required(("relations.view_revisionrecord","relations.add_revisionrecord"), raise_exception=True)
@require_http_methods(["GET","POST"])
def draft_create_view(request, namespace, material_id):
    if namespace not in MATERIAL_TYPES:
        raise Http404
    material = get_object_or_404(apps.get_model(namespace,MATERIAL_TYPES[namespace][0]),pk=material_id)
    if material.visibility == "archived":
        return HttpResponseForbidden()
    previous = RevisionRecord.objects.filter(namespace=namespace,material_id=material_id,status="published").first()
    form = DraftForm(request.POST if request.method == "POST" else None,initial={"title":material.title,"description":material.description,"search_keywords":previous.snapshot.get("search_keywords", "") if previous else ""})
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        try:
            previous = RevisionRecord.objects.filter(namespace=namespace,material_id=material_id,status="published").first()
            snapshot = {**(previous.snapshot if previous else {}),"title":data["title"],"description":data["description"]}
            if "search_keywords" in request.POST:
                if data["search_keywords"] or "search_keywords" in snapshot:
                    snapshot["search_keywords"] = data["search_keywords"]
            revision = create_revision(namespace,material_id,request.POST.get("kind"),request.user,snapshot,data["changelog_internal"],data["changelog_public"])
        except ValidationError as exc:
            form.add_error(None,exc)
        else:
            messages.success(request, "Черновик создан.")
            return redirect("pulse_material_card",namespace=namespace,material_id=material_id)
    return render(request,"relations/draft_edit.html",{"material":material,"form":form})


from .services import edit_review_changelog

class ReviewChangelogForm(forms.Form):
    internal = forms.CharField(label="Техническое описание изменений",widget=forms.Textarea)
    public = forms.CharField(label="Публичное описание изменений",required=False,widget=forms.Textarea)
    expected = forms.CharField(widget=forms.HiddenInput)

@permission_required(("relations.view_revisionrecord","relations.change_revisionrecord","relations.validate_revisionrecord"),raise_exception=True)
@require_http_methods(["GET","POST"])
def review_changelog_view(request, revision_id):
    revision = get_object_or_404(RevisionRecord,pk=revision_id)
    if revision.status not in ("review","validated"):
        return HttpResponseForbidden()
    form = ReviewChangelogForm(request.POST if request.method == "POST" else None,initial={"internal":revision.changelog_internal,"public":revision.changelog_public,"expected":revision.updated_at.isoformat()})
    if request.method == "POST" and form.is_valid():
        try:
            edit_review_changelog(revision.pk,request.user,form.cleaned_data["internal"],form.cleaned_data["public"],form.cleaned_data["expected"])
        except ValidationError as exc:
            form.add_error(None,exc)
        else:
            messages.success(request, "Описание изменений сохранено.")
            return redirect("pulse_revision_review",revision_id=revision.pk)
    return render(request,"relations/review_changelog.html",{"revision":revision,"form":form})


from .services import create_material

class NewMaterialForm(DraftForm):
    namespace = forms.ChoiceField(label="Раздел")
    slug = forms.SlugField(label="URL-идентификатор",max_length=100)

@permission_required(("relations.view_revisionrecord","relations.add_revisionrecord"),raise_exception=True)
@require_http_methods(["GET","POST"])
def material_create_view(request):
    choices = [(key,label) for key,(model,label) in MATERIAL_TYPES.items() if request.user.has_perm(f"{key}.add_{model.lower()}")]
    if not choices:
        return HttpResponseForbidden()
    form = NewMaterialForm(request.POST if request.method == "POST" else None,initial={"namespace":request.GET.get("namespace"),"changelog_internal":"Первичная редакция"})
    form.fields["namespace"].choices = choices
    form.order_fields(["namespace","title","slug","description","search_keywords","changelog_internal","changelog_public"])
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        try:
            material,revision = create_material(data["namespace"],data["slug"],request.user,{"title":data["title"],"description":data["description"],"search_keywords":data["search_keywords"]},data["changelog_internal"],data["changelog_public"])
        except ValidationError as exc:
            form.add_error(None,ValidationError(exc.messages))
        else:
            messages.success(request, "Материал и первая редакция созданы.")
            return redirect("pulse_material_card",namespace=revision.namespace,material_id=material.pk)
    return render(request,"relations/material_create.html",{"form":form})

@permission_required(("relations.view_revisionrecord","relations.publish_revisionrecord"),raise_exception=True)
@require_http_methods(["GET","POST"])
def publish_view(request, revision_id):
    from django.db import transaction
    revision = get_object_or_404(RevisionRecord,pk=revision_id)
    if revision.namespace not in MATERIAL_TYPES:
        raise Http404
    model=apps.get_model(revision.namespace,MATERIAL_TYPES[revision.namespace][0])
    material=get_object_or_404(model,pk=revision.material_id)
    if revision.status != "validated" or material.clinical_blocked or material.visibility == "archived":
        return HttpResponseForbidden()
    previous=RevisionRecord.objects.filter(namespace=revision.namespace,material_id=material.pk,status="published").first()
    error=""
    if request.method == "POST":
        try:
            with transaction.atomic():
                locked=model.objects.select_for_update().get(pk=material.pk)
                current=RevisionRecord.objects.select_for_update().get(pk=revision.pk)
                if locked.clinical_blocked or locked.visibility == "archived":
                    raise ValidationError("Доступность материала изменилась.")
                if request.POST.get("expected") != current.updated_at.isoformat():
                    raise ValidationError("Редакция изменилась. Откройте подтверждение повторно.")
                publish_revision(current.pk,request.user)
        except ValidationError as exc:
            error="; ".join(exc.messages)
        except PermissionDenied:
            return HttpResponseForbidden()
        else:
            messages.success(request, "Редакция опубликована.")
            return redirect("pulse_material_card",namespace=revision.namespace,material_id=material.pk)
    return render(request,"relations/publish.html",{"revision":revision,"material":material,"previous":previous,"expected":revision.updated_at.isoformat(),"error":error,"availability":material_availability(revision.namespace,material.pk)})
