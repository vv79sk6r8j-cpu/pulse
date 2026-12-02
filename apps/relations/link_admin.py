from django import forms
from django.contrib.auth.decorators import permission_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.http import Http404
from django.views.decorators.http import require_http_methods
from apps.calculators.models import Calculator
from apps.clinical_content.models import Article
from .models import ArticleCalculatorLink


class LinkForm(forms.ModelForm):
    class Meta:
        model = ArticleCalculatorLink
        fields = ["article", "calculator", "position", "visible", "description"]
        labels = {"article": "Статья", "calculator": "Калькулятор", "position": "Порядок",
                  "visible": "Отображать связь", "description": "Описание"}

    def __init__(self, *args, namespace, material, **kwargs):
        super().__init__(*args, **kwargs)
        field = "article" if namespace == "clinical_content" else "calculator"
        self.fields[field].queryset = type(material).objects.filter(pk=material.pk)
        self.fields[field].initial = material.pk
        self.fields[field].disabled = True


@permission_required("relations.view_revisionrecord", raise_exception=True)
@require_http_methods(["GET", "POST"])
def link_editor(request, namespace, material_id, link_id=None):
    if namespace not in ("clinical_content", "calculators"):
        raise Http404
    model, field = (Article, "article") if namespace == "clinical_content" else (Calculator, "calculator")
    material = get_object_or_404(model, pk=material_id)
    if not request.user.has_perms((f"{namespace}.change_{model._meta.model_name}", "relations.validate_revisionrecord")):
        raise PermissionDenied
    links = ArticleCalculatorLink.objects.filter(**{field: material}).select_related("article", "calculator")
    instance = get_object_or_404(links, pk=link_id) if link_id is not None else None
    permission = "change" if instance else "add"
    if not request.user.has_perm(f"relations.{permission}_articlecalculatorlink"):
        raise PermissionDenied
    form = LinkForm(request.POST if request.method == "POST" else None,
                    instance=instance, namespace=namespace, material=material)
    if request.method == "POST":
        if request.POST.get("action") == "delete":
            if instance is None or not request.user.has_perm("relations.delete_articlecalculatorlink"):
                raise PermissionDenied
            instance.delete()
            return redirect("pulse_material_card", namespace=namespace, material_id=material.pk)
        if form.is_valid():
            form.save()
            return redirect("pulse_material_card", namespace=namespace, material_id=material.pk)
    return render(request, "relations/link_edit.html", {"form": form, "material": material,
                  "namespace": namespace, "link": instance})
