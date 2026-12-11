from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet
from apps.relations.twix_columns import MaterialColumns
from wagtail.admin.panels import FieldPanel
from django.urls import reverse
from django.utils.html import format_html
from .models import Reference
from django.shortcuts import redirect
from wagtail.admin.views.generic.models import CreateView

class ReferenceCreateView(CreateView):
    def get(self, request, *args, **kwargs):
        return redirect(reverse("pulse_material_create") + "?namespace=references")

    def post(self, request, *args, **kwargs):
        return self.get(request, *args, **kwargs)

class MaterialViewSet(MaterialColumns, SnippetViewSet):
    model = Reference
    add_view_class = ReferenceCreateView
    panels = [FieldPanel("slug"), FieldPanel("position")]
    list_display = MaterialColumns.list_display

register_snippet(MaterialViewSet)


from django import forms
from django.contrib import messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.shortcuts import render, redirect
from django.urls import path
from wagtail import hooks
from apps.relations.editorial import RevisionRecord
from .import_icd10 import import_icd10
from .frnsi import normalize_frnsi
import io
import zipfile


class ICD10ImportForm(forms.Form):
    revision = forms.ModelChoiceField(queryset=RevisionRecord.objects.none(), label="Черновик МКБ-10")
    source_url = forms.URLField(label="Источник", max_length=1000)
    source_edition = forms.CharField(label="Редакция источника", max_length=250)
    effective_date = forms.DateField(label="Дата актуальности", required=False)
    source_format = forms.ChoiceField(label="Формат", choices=[("frnsi", "ФРНСИ (JSON или ZIP)"), ("normalized", "Нормализованный JSON")])
    source = forms.FileField(label="Классификатор JSON / ZIP")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["revision"].queryset = RevisionRecord.objects.filter(
            namespace="references", status=RevisionRecord.Status.DRAFT,
            material_id__in=Reference.objects.filter(slug="icd-10").values("pk"))

    def clean_source(self):
        source = self.cleaned_data["source"]
        if source.size > 50 * 1024 * 1024:
            raise forms.ValidationError("Максимальный размер файла — 50 МБ.")
        return source


def icd10_import_view(request):
    if not request.user.has_perms(("references.change_reference", "relations.change_revisionrecord")):
        raise PermissionDenied
    form = ICD10ImportForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        try:
            payload = data["source"].read()
            if data["source_format"] == "frnsi":
                if zipfile.is_zipfile(io.BytesIO(payload)):
                    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
                        members = [item for item in archive.infolist() if not item.is_dir() and item.filename.lower().endswith(".json")]
                        if len(members) != 1 or members[0].file_size > 50 * 1024 * 1024:
                            raise ValueError("ZIP должен содержать один JSON размером до 50 МБ.")
                        payload = archive.read(members[0])
                payload = normalize_frnsi(payload, approved_codable_ids=[])
            dataset = import_icd10(revision_id=data["revision"].pk,
                source_url=data["source_url"], source_edition=data["source_edition"],
                effective_date=data["effective_date"], source_bytes=payload)
        except (ValidationError, ValueError, TypeError, KeyError, AttributeError, zipfile.BadZipFile, RuntimeError) as exc:
            form.add_error(None, str(exc))
        else:
            messages.success(request, f"Импортировано записей: {dataset.import_report['nodes']}.")
            return redirect("pulse_icd10_import")
    return render(request, "references/icd10_import.html", {"form": form})


@hooks.register("register_admin_urls")
def register_icd10_import_url():
    return [path("references/icd10/import/", icd10_import_view, name="pulse_icd10_import")]


@hooks.register("register_admin_menu_item")
def register_icd10_import_menu():
    from wagtail.admin.menu import MenuItem

    class ImportMenuItem(MenuItem):
        def is_shown(self, request):
            return request.user.has_perms(("references.change_reference", "relations.change_revisionrecord"))

    return ImportMenuItem("Импорт МКБ-10", reverse("pulse_icd10_import"), icon_name="upload", order=900)


from django.db import transaction
from django.utils import timezone
from .models import ICD10Dataset
from apps.relations.editorial import RevisionEvent


class ICD10RightsForm(forms.Form):
    dataset = forms.ModelChoiceField(queryset=ICD10Dataset.objects.none(), label="Набор данных")
    evidence = forms.CharField(label="Основание использования и распространения", widget=forms.Textarea, max_length=4000)
    confirmed = forms.BooleanField(label="Подтверждаю проверку прав на источник")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["dataset"].queryset = ICD10Dataset.objects.filter(
            revision__status__in=[RevisionRecord.Status.DRAFT, RevisionRecord.Status.CHANGES],
            revision__namespace="references").select_related("revision")


def icd10_rights_view(request):
    if not request.user.has_perms(("references.change_reference", "relations.validate_revisionrecord", "relations.change_revisionrecord")):
        raise PermissionDenied
    form = ICD10RightsForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            selected = form.cleaned_data["dataset"]
            revision = RevisionRecord.objects.select_for_update().get(pk=selected.revision_id)
            dataset = ICD10Dataset.objects.select_for_update().get(pk=selected.pk)
            if revision.status not in (RevisionRecord.Status.DRAFT, RevisionRecord.Status.CHANGES):
                form.add_error(None, "Редакция больше не является черновиком.")
            else:
                report = dict(dataset.import_report)
                report.update(source_rights_verified=True,
                    source_rights_evidence=form.cleaned_data["evidence"],
                    source_rights_verified_by=request.user.pk,
                    source_rights_verified_at=timezone.now().isoformat())
                dataset.import_report = report
                dataset.save(update_fields=["import_report"])
                RevisionEvent.objects.create(revision=revision, actor=request.user,
                    previous_status=revision.status, new_status=revision.status,
                    comment="Подтверждение прав на источник МКБ-10: " + form.cleaned_data["evidence"])
                messages.success(request, "Подтверждение сохранено.")
                return redirect("pulse_icd10_rights")
    return render(request, "references/icd10_import.html", {"form": form, "rights_mode": True})


@hooks.register("register_admin_urls")
def register_icd10_rights_url():
    return [path("references/icd10/rights/", icd10_rights_view, name="pulse_icd10_rights")]


@hooks.register("register_admin_menu_item")
def register_icd10_rights_menu():
    from wagtail.admin.menu import MenuItem

    class RightsMenuItem(MenuItem):
        def is_shown(self, request):
            return request.user.has_perms(("references.change_reference", "relations.validate_revisionrecord", "relations.change_revisionrecord"))

    return RightsMenuItem("Права на источник МКБ-10", reverse("pulse_icd10_rights"), icon_name="lock", order=901)


class ICD10CodabilityForm(forms.Form):
    dataset = forms.ModelChoiceField(queryset=ICD10Dataset.objects.none(), label="Набор данных")
    approved_ids = forms.CharField(label="Полный список разрешённых ID (по одному на строку)", widget=forms.Textarea, max_length=2000000)
    evidence = forms.CharField(label="Основание клинической проверки", widget=forms.Textarea, max_length=4000)
    confirmed = forms.BooleanField(label="Подтверждаю полный список допустимых кодов")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["dataset"].queryset = ICD10Dataset.objects.filter(
            revision__status__in=[RevisionRecord.Status.DRAFT, RevisionRecord.Status.CHANGES], revision__namespace="references",
            revision__material_id__in=Reference.objects.filter(slug="icd-10").values("pk"))


def icd10_codability_view(request):
    from .models import ICD10Node
    if not request.user.has_perms(("references.change_reference", "relations.validate_revisionrecord", "relations.change_revisionrecord")):
        raise PermissionDenied
    form = ICD10CodabilityForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            selected = form.cleaned_data["dataset"]
            revision = RevisionRecord.objects.select_for_update().get(pk=selected.revision_id)
            dataset = ICD10Dataset.objects.select_for_update().get(pk=selected.pk)
            approved = set(form.cleaned_data["approved_ids"].split())
            eligible = dict(dataset.nodes.filter(kind__in=["category", "subcategory"]).values_list("identity__key", "pk"))
            if revision.status not in (RevisionRecord.Status.DRAFT, RevisionRecord.Status.CHANGES):
                form.add_error(None, "Редакция больше не является черновиком.")
            elif not approved or approved - eligible.keys():
                form.add_error("approved_ids", "Список пуст или содержит неизвестные ID либо группировочные рубрики.")
            else:
                dataset.nodes.filter(is_codable=True).update(is_codable=False)
                ids = [eligible[key] for key in approved]
                for start in range(0, len(ids), 1000):
                    ICD10Node.objects.filter(dataset=dataset, pk__in=ids[start:start+1000]).update(is_codable=True)
                report = dict(dataset.import_report)
                report.update(codable=len(ids), codability_verified=True,
                    codability_evidence=form.cleaned_data["evidence"],
                    codability_verified_by=request.user.pk,
                    codability_verified_at=timezone.now().isoformat())
                dataset.import_report = report
                dataset.save(update_fields=["import_report"])
                RevisionEvent.objects.create(revision=revision, actor=request.user,
                    previous_status=revision.status, new_status=revision.status,
                    comment=f"Проверка допустимости кодирования МКБ-10: {len(ids)} кодов. " + form.cleaned_data["evidence"])
                messages.success(request, f"Подтверждено кодов: {len(ids)}.")
                return redirect("pulse_icd10_codability")
    return render(request, "references/icd10_import.html", {"form": form, "codability_mode": True})


@hooks.register("register_admin_urls")
def register_icd10_codability_url():
    return [path("references/icd10/codability/", icd10_codability_view, name="pulse_icd10_codability")]


@hooks.register("register_admin_menu_item")
def register_icd10_codability_menu():
    from wagtail.admin.menu import MenuItem

    class CodabilityMenuItem(MenuItem):
        def is_shown(self, request):
            return request.user.has_perms(("references.change_reference", "relations.validate_revisionrecord", "relations.change_revisionrecord"))

    return CodabilityMenuItem("Кодирование МКБ-10", reverse("pulse_icd10_codability"), icon_name="list-ul", order=902)


class ICD10ReportForm(forms.Form):
    dataset = forms.ModelChoiceField(queryset=ICD10Dataset.objects.none(), label="Набор данных")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["dataset"].queryset = ICD10Dataset.objects.filter(
            revision__namespace="references",
            revision__material_id__in=Reference.objects.filter(slug="icd-10").values("pk")).select_related("revision")


def icd10_report_view(request):
    from django.db.models import Count, Q
    if not request.user.has_perms(("references.change_reference", "relations.change_revisionrecord")):
        raise PermissionDenied
    form = ICD10ReportForm(request.GET or None)
    report = None
    if form.is_valid():
        dataset = form.cleaned_data["dataset"]
        counts = dataset.nodes.aggregate(total=Count("pk"),
            chapters=Count("pk", filter=Q(kind="chapter")),
            blocks=Count("pk", filter=Q(kind="block")),
            categories=Count("pk", filter=Q(kind="category")),
            subcategories=Count("pk", filter=Q(kind="subcategory")),
            leaves=Count("pk", filter=Q(is_leaf=True)),
            codable=Count("pk", filter=Q(is_codable=True)))
        report = [
            ("Редакция источника", dataset.source_edition),
            ("Источник", dataset.source_url),
            ("SHA-256 импортированных данных", dataset.source_sha256),
            ("Всего записей", counts["total"]),
            ("Классы", counts["chapters"]), ("Блоки", counts["blocks"]),
            ("Рубрики", counts["categories"]), ("Подрубрики", counts["subcategories"]),
            ("Конечные записи", counts["leaves"]), ("Допустимые коды", counts["codable"]),
            ("Количество совпадает с отчётом импорта", "Да" if counts["total"] == dataset.import_report.get("nodes") else "Нет"),
            ("Права проверены", "Да" if dataset.import_report.get("source_rights_verified") else "Нет"),
            ("Допустимость кодирования проверена", "Да" if dataset.import_report.get("codability_verified") else "Нет"),
            ("Полнота относительно официального источника", "Не подтверждена автоматически"),
        ]
    return render(request, "references/icd10_import.html", {"form": form, "report_mode": True, "report": report})


@hooks.register("register_admin_urls")
def register_icd10_report_url():
    return [path("references/icd10/report/", icd10_report_view, name="pulse_icd10_report")]


@hooks.register("register_admin_menu_item")
def register_icd10_report_menu():
    from wagtail.admin.menu import MenuItem

    class ReportMenuItem(MenuItem):
        def is_shown(self, request):
            return request.user.has_perms(("references.change_reference", "relations.change_revisionrecord"))

    return ReportMenuItem("Отчёт МКБ-10", reverse("pulse_icd10_report"), icon_name="list-ul", order=903)


from .import_kes import import_kes
from .models import KESDataset


class KESImportForm(forms.Form):
    revision = forms.ModelChoiceField(queryset=RevisionRecord.objects.none(), label="Черновик КЭС")
    source = forms.FileField(label="Набор тарифов JSON")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["revision"].queryset = RevisionRecord.objects.filter(
            namespace="references", status=RevisionRecord.Status.DRAFT,
            material_id__in=Reference.objects.filter(slug="kes").values("pk"))

    def clean_source(self):
        source = self.cleaned_data["source"]
        if source.size > 5 * 1024 * 1024:
            raise forms.ValidationError("Максимальный размер файла — 5 МБ.")
        return source


def kes_import_view(request):
    if not request.user.has_perms(("references.change_reference", "relations.change_revisionrecord")):
        raise PermissionDenied
    form = KESImportForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        try:
            dataset = import_kes(revision_id=form.cleaned_data["revision"].pk,
                                 source_bytes=form.cleaned_data["source"].read())
        except (ValidationError, ValueError, TypeError, KeyError, AttributeError) as exc:
            form.add_error(None, str(exc))
        else:
            messages.success(request, f"Импортировано тарифов: {dataset.import_report['entries']}.")
            return redirect("pulse_kes_import")
    datasets = KESDataset.objects.select_related("region", "revision").prefetch_related("groups")
    return render(request, "references/kes_import.html", {"form": form, "datasets": datasets})


@hooks.register("register_admin_urls")
def register_kes_import_url():
    return [path("references/kes/import/", kes_import_view, name="pulse_kes_import")]


@hooks.register("register_admin_menu_item")
def register_kes_import_menu():
    from wagtail.admin.menu import MenuItem

    class ImportMenuItem(MenuItem):
        def is_shown(self, request):
            return request.user.has_perms(("references.change_reference", "relations.change_revisionrecord"))

    return ImportMenuItem("Импорт КЭС", reverse("pulse_kes_import"), icon_name="upload", order=904)


class KESVerificationForm(forms.Form):
    dataset = forms.ModelChoiceField(queryset=KESDataset.objects.none(), label="Набор тарифов")
    evidence = forms.CharField(label="Официальный источник, редакция и основание использования", widget=forms.Textarea, max_length=4000)
    source_confirmed = forms.BooleanField(label="Подтверждаю сверку тарифов с официальным источником")
    rights_confirmed = forms.BooleanField(label="Подтверждаю проверку прав на использование")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["dataset"].queryset = KESDataset.objects.filter(
            revision__status__in=[RevisionRecord.Status.DRAFT, RevisionRecord.Status.CHANGES],
            revision__namespace="references",
            revision__material_id__in=Reference.objects.filter(slug="kes").values("pk"))


def kes_verification_view(request):
    if not request.user.has_perms(("references.change_reference", "relations.change_revisionrecord", "relations.validate_revisionrecord")):
        raise PermissionDenied
    form = KESVerificationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            selected = form.cleaned_data["dataset"]
            revision = RevisionRecord.objects.select_for_update().get(pk=selected.revision_id)
            dataset = KESDataset.objects.select_for_update().get(pk=selected.pk)
            if revision.status not in (RevisionRecord.Status.DRAFT, RevisionRecord.Status.CHANGES):
                form.add_error(None, "Редакция больше не доступна для изменения.")
            else:
                report = dict(dataset.import_report)
                report.update(source_verified=True, source_rights_verified=True,
                              verification_evidence=form.cleaned_data["evidence"],
                              verified_by=request.user.pk, verified_at=timezone.now().isoformat())
                dataset.import_report = report
                dataset.save(update_fields=["import_report"])
                RevisionEvent.objects.create(revision=revision, actor=request.user,
                    previous_status=revision.status, new_status=revision.status,
                    comment="Проверка источника КЭС: " + form.cleaned_data["evidence"])
                messages.success(request, "Подтверждение сохранено.")
                return redirect("pulse_kes_import")
    return render(request, "references/kes_import.html", {"form": form, "verification_mode": True})


@hooks.register("register_admin_urls")
def register_kes_verification_url():
    return [path("references/kes/verify/", kes_verification_view, name="pulse_kes_verify")]


from .models import KESRegion


class KESRegionViewSet(SnippetViewSet):
    model = KESRegion
    panels = [FieldPanel("code", read_only=True), FieldPanel("title", read_only=True), FieldPanel("enabled")]
    list_display = ["code", "title", "enabled"]
    icon = "site"
    add_to_admin_menu = True
    menu_label = "Регионы КЭС"
    menu_order = 905


register_snippet(KESRegionViewSet)


from django.views.decorators.http import require_http_methods


@require_http_methods(["GET"])
def reference_record_browser(request, kind):
    from django.core.paginator import Paginator
    from django.db.models import Q
    from .models import ICD10Node, KESEntry
    if not request.user.has_perms(("references.view_reference", "relations.view_revisionrecord")):
        raise PermissionDenied
    icd = kind == "icd10"
    model = ICD10Dataset if icd else KESDataset
    slug = "icd-10" if icd else "kes"

    class BrowserForm(forms.Form):
        dataset = forms.ModelChoiceField(label="Набор данных", queryset=model.objects.filter(
            revision__namespace="references",
            revision__material_id__in=Reference.objects.filter(slug=slug).values("pk")
        ).select_related("revision").order_by("-pk"))
        q = forms.CharField(label="Код или название", required=False, max_length=200)

    form = BrowserForm(request.GET or None)
    dataset = page = None
    query = ""
    if form.is_valid():
        dataset = form.cleaned_data["dataset"]
        query = form.cleaned_data["q"]
        records = ICD10Node.objects.filter(dataset=dataset) if icd else KESEntry.objects.filter(group__dataset=dataset).select_related("group")
        if query:
            from .icd10 import normalize_code
            normalized = normalize_code(query)
            criteria = Q(code__icontains=query) | Q(title__icontains=query)
            if normalized:
                criteria |= Q(normalized_code__icontains=normalized)
            records = records.filter(criteria)
        page = Paginator(records.order_by("normalized_code", "pk"), 50).get_page(request.GET.get("page"))
    return render(request, "references/record_browser.html", {
        "form": form, "dataset": dataset, "page": page, "query": query,
        "icd": icd, "title": "Записи МКБ-10" if icd else "Записи КЭС"})


@hooks.register("register_admin_urls")
def reference_browser_urls():
    return [
        path("references/icd10/records/", reference_record_browser, {"kind": "icd10"}, name="pulse_icd10_records"),
        path("references/kes/records/", reference_record_browser, {"kind": "kes"}, name="pulse_kes_records"),
    ]


def reference_browser_menu_item(route, label):
    from wagtail.admin.menu import MenuItem
    class BrowserMenuItem(MenuItem):
        def is_shown(self, request):
            return request.user.has_perms(("references.view_reference", "relations.view_revisionrecord"))
    return BrowserMenuItem(label, reverse(route), icon_name="list-ul")


@hooks.register("register_admin_menu_item")
def icd10_browser_menu():
    return reference_browser_menu_item("pulse_icd10_records", "Записи МКБ-10")


@hooks.register("register_admin_menu_item")
def kes_browser_menu():
    return reference_browser_menu_item("pulse_kes_records", "Записи КЭС")


@require_http_methods(["GET", "POST"])
def reference_record_edit(request, kind, dataset_id, record_id):
    from django.shortcuts import get_object_or_404
    from .models import ICD10Node, KESEntry
    import json
    if not request.user.has_perms(("references.view_reference", "references.change_reference",
                                   "relations.view_revisionrecord", "relations.change_revisionrecord")):
        raise PermissionDenied
    icd = kind == "icd10"
    model = ICD10Dataset if icd else KESDataset
    slug = "icd-10" if icd else "kes"
    route = "pulse_icd10_records" if icd else "pulse_kes_records"
    with transaction.atomic():
        dataset = get_object_or_404(model.objects.filter(
            revision__namespace="references",
            revision__material_id__in=Reference.objects.filter(slug=slug).values("pk")), pk=dataset_id)
        revision = RevisionRecord.objects.select_for_update().get(pk=dataset.revision_id)
        if revision.status not in (RevisionRecord.Status.DRAFT, RevisionRecord.Status.CHANGES):
            raise PermissionDenied
        if not (request.user.is_superuser or revision.author_id == request.user.pk):
            raise PermissionDenied
        dataset = model.objects.select_for_update().get(pk=dataset.pk)
        records = ICD10Node.objects.filter(dataset=dataset) if icd else KESEntry.objects.filter(group__dataset=dataset)
        record = get_object_or_404(records.select_for_update(), pk=record_id)

        class RecordForm(forms.Form):
            title = forms.CharField(label="Название", max_length=500 if icd else 4000, strip=False, widget=forms.Textarea)
            reason = forms.CharField(label="Обоснование изменения", max_length=2000, widget=forms.Textarea)
            expected_state = forms.CharField(widget=forms.HiddenInput)

        from django.utils.crypto import salted_hmac
        state_fields = ["title", "notes", "inclusions", "exclusions", "cross_references", "synonyms"] if icd else ["title", "nomenclature_codes"]
        state = salted_hmac("twix.reference.edit", json.dumps([kind, revision.pk, dataset.pk, record.pk, {field: getattr(record, field) for field in state_fields}], sort_keys=True, ensure_ascii=False)).hexdigest()
        initial = {"title": record.title, "expected_state": state}
        if icd:
            RecordForm.base_fields["notes"] = forms.CharField(label="Примечания", required=False, max_length=20000, strip=False, widget=forms.Textarea)
            initial["notes"] = record.notes
        list_labels = {"inclusions": "Включения", "exclusions": "Исключения",
                       "cross_references": "Перекрёстные ссылки", "synonyms": "Синонимы"} if icd else {
                       "nomenclature_codes": "Коды номенклатуры медицинских услуг"}

        for field, label in list_labels.items():
            RecordForm.base_fields[field] = forms.CharField(label=label, required=False,
                max_length=50000, strip=False, widget=forms.Textarea(attrs={"rows": 4}),
                help_text="Каждое значение с новой строки. Пустое поле — пустой список.")
            initial[field] = "\n".join(getattr(record, field))
        form = RecordForm(request.POST if request.method == "POST" else None, initial=initial)
        if request.method == "POST" and form.is_valid():
            from django.utils.crypto import constant_time_compare
            if not constant_time_compare(form.cleaned_data["expected_state"], state):
                form.add_error(None, "Запись уже изменена. Откройте её повторно, чтобы не потерять чужие изменения.")
                return render(request, "references/record_edit.html", {"form": form, "record": record,
                    "dataset": dataset, "back_url": reverse(route) + "?dataset=" + str(dataset.pk)})
            fields = (["title", "notes"] if icd else ["title"]) + list(list_labels)
            before = {field: getattr(record, field) for field in fields}
            after = {field: form.cleaned_data[field] for field in fields}
            for field in ("title", "notes") if icd else ("title",):
                if after[field].replace("\r\n", "\n") == before[field].replace("\r\n", "\n"):
                    after[field] = before[field]
            if not after["title"].strip():
                form.add_error("title", "Название не может состоять только из пробелов.")
                return render(request, "references/record_edit.html", {"form": form, "record": record,
                    "dataset": dataset, "back_url": reverse(route) + "?dataset=" + str(dataset.pk)})
            for field in list_labels:
                raw = after[field]
                # Preserve imported multiline values when the editor leaves them unchanged.
                if raw.replace("\r\n", "\n") == initial[field].replace("\r\n", "\n"):
                    after[field] = before[field]
                else:
                    after[field] = [line.strip() for line in raw.splitlines() if line.strip()]
            if before != after:
                for field, value in after.items():
                    setattr(record, field, value)
                try:
                    record.full_clean()
                except ValidationError as exc:
                    form.add_error(None, ValidationError(exc.messages))
                    return render(request, "references/record_edit.html", {"form": form, "record": record,
                        "dataset": dataset, "back_url": reverse(route) + "?dataset=" + str(dataset.pk)})
                record.save(update_fields=fields)
                report = dict(dataset.import_report)
                if icd:
                    report["codability_verified"] = False
                    report["source_rights_verified"] = False
                else:
                    report["source_verified"] = False
                    report["source_rights_verified"] = False
                dataset.import_report = report
                dataset.save(update_fields=["import_report"])
                RevisionEvent.objects.create(revision=revision, actor=request.user,
                    previous_status=revision.status, new_status=revision.status,
                    comment=json.dumps({"event": "reference_record_edit", "record_id": record.pk, "code": record.code,
                        "before": before, "after": after, "reason": form.cleaned_data["reason"]}, ensure_ascii=False))
                messages.success(request, "Запись изменена. Требуется повторная проверка.")
            return redirect(reverse(route) + "?dataset=" + str(dataset.pk))
    return render(request, "references/record_edit.html", {"form": form, "record": record,
        "dataset": dataset, "back_url": reverse(route) + "?dataset=" + str(dataset.pk)})


@hooks.register("register_admin_urls")
def reference_edit_urls():
    return [
        path("references/icd10/records/<int:dataset_id>/<int:record_id>/", reference_record_edit, {"kind": "icd10"}, name="pulse_icd10_record_edit"),
        path("references/kes/records/<int:dataset_id>/<int:record_id>/", reference_record_edit, {"kind": "kes"}, name="pulse_kes_record_edit"),
    ]


@require_http_methods(["GET"])
def reference_record_history(request, kind, dataset_id, record_id):
    import json
    from django.shortcuts import get_object_or_404
    from .models import ICD10Node, KESEntry
    if not request.user.has_perms(("references.view_reference", "relations.view_revisionrecord")):
        raise PermissionDenied
    icd = kind == "icd10"
    model = ICD10Dataset if icd else KESDataset
    slug = "icd-10" if icd else "kes"
    dataset = get_object_or_404(model.objects.select_related("revision").filter(
        revision__namespace="references",
        revision__material_id__in=Reference.objects.filter(slug=slug).values("pk")), pk=dataset_id)
    records = ICD10Node.objects.filter(dataset=dataset) if icd else KESEntry.objects.filter(group__dataset=dataset)
    record = get_object_or_404(records, pk=record_id)
    history = []
    for event in dataset.revision.events.select_related("actor").order_by("-created_at", "-pk"):
        try:
            payload = json.loads(event.comment)
        except (ValueError, TypeError):
            continue
        if not isinstance(payload, dict) or payload.get("record_id") != record.pk:
            continue
        if payload.get("event") not in (None, "reference_record_edit") or "before" not in payload or "after" not in payload:
            continue
        before, after = payload["before"], payload["after"]
        if isinstance(before, str) and isinstance(after, str):
            before, after = {"title": before}, {"title": after}
        if not isinstance(before, dict) or not isinstance(after, dict):
            continue
        labels = {"title": "Название", "notes": "Примечания", "inclusions": "Включения",
                  "exclusions": "Исключения", "cross_references": "Перекрёстные ссылки",
                  "synonyms": "Синонимы", "nomenclature_codes": "Коды номенклатуры медицинских услуг"}
        changes = [{"label": labels.get(field, field), "before": value, "after": after.get(field)}
                   for field, value in before.items() if value != after.get(field)]
        history.append({"event": event, "changes": changes, "reason": payload.get("reason", "")})
    route = "pulse_icd10_records" if icd else "pulse_kes_records"
    return render(request, "references/record_history.html", {"record": record, "dataset": dataset,
        "history": history, "back_url": reverse(route) + "?dataset=" + str(dataset.pk)})


@hooks.register("register_admin_urls")
def reference_history_urls():
    return [
        path("references/icd10/records/<int:dataset_id>/<int:record_id>/history/", reference_record_history, {"kind": "icd10"}, name="pulse_icd10_record_history"),
        path("references/kes/records/<int:dataset_id>/<int:record_id>/history/", reference_record_history, {"kind": "kes"}, name="pulse_kes_record_history"),
    ]
