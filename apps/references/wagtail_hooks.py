from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet
from wagtail.admin.panels import FieldPanel
from django.urls import reverse
from django.utils.html import format_html
from .models import Reference

class MaterialViewSet(SnippetViewSet):
    model = Reference
    panels = [FieldPanel("slug"), FieldPanel("position")]
    list_display = ["title", "slug", "effective_status", "material_card_link"]

register_snippet(MaterialViewSet)


from django import forms
from django.contrib import messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.shortcuts import render, redirect
from django.urls import path
from wagtail import hooks
from apps.relations.editorial import RevisionRecord
from .import_icd10 import import_icd10


class ICD10ImportForm(forms.Form):
    revision = forms.ModelChoiceField(queryset=RevisionRecord.objects.none(), label="Черновик МКБ-10")
    source_url = forms.URLField(label="Источник", max_length=1000)
    source_edition = forms.CharField(label="Редакция источника", max_length=250)
    effective_date = forms.DateField(label="Дата актуальности", required=False)
    source = forms.FileField(label="Классификатор JSON")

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
            dataset = import_icd10(revision_id=data["revision"].pk,
                source_url=data["source_url"], source_edition=data["source_edition"],
                effective_date=data["effective_date"], source_bytes=data["source"].read())
        except (ValidationError, ValueError, TypeError, KeyError, AttributeError) as exc:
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
