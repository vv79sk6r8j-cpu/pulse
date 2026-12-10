from django import forms
from django.apps import apps
from django.contrib.auth.decorators import permission_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.http import Http404
from django.views.decorators.http import require_http_methods
from .availability import MODELS
from .models import MaterialLink


def material_links(namespace, material):
    return MaterialLink.objects.filter(Q(source_namespace=namespace, source_id=material.pk) | Q(target_namespace=namespace, target_id=material.pk))


def link_rows(namespace, material):
    rows = []
    for link in material_links(namespace, material):
        forward = (link.source_namespace, link.source_id) == (namespace, material.pk)
        ns, pk = (link.target_namespace, link.target_id) if forward else (link.source_namespace, link.source_id)
        target = apps.get_model(ns, MODELS[ns]).objects.filter(pk=pk).first() if ns in MODELS else None
        rows.append(dict(pk=link.pk, title=target.title if target else "Материал удалён", visible=link.visible, position=link.position, description=link.source_description if forward else link.target_description))
    return rows


class LinkForm(forms.Form):
    target = forms.ChoiceField(label="Связанный материал")
    description = forms.CharField(label="Описание прямой связи", required=False, widget=forms.Textarea)
    reverse_description = forms.CharField(label="Описание обратной связи", required=False, widget=forms.Textarea)
    position = forms.IntegerField(label="Порядок", min_value=0, initial=0)
    visible = forms.BooleanField(label="Отображать связь", required=False, initial=True)

    def __init__(self, *args, namespace, material, instance=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.endpoint = (namespace, material.pk)
        self.instance = instance
        self.fields["target"].choices = [(ns+":"+str(obj.pk), ns+" — "+obj.title) for ns, model in MODELS.items() for obj in apps.get_model(ns, model).objects.order_by("title") if (ns,obj.pk) != self.endpoint]
        if instance:
            forward = (instance.source_namespace, instance.source_id) == self.endpoint
            ns, pk = (instance.target_namespace, instance.target_id) if forward else (instance.source_namespace, instance.source_id)
            self.initial.update(target=ns+":"+str(pk), description=instance.source_description if forward else instance.target_description, reverse_description=instance.target_description if forward else instance.source_description, position=instance.position, visible=instance.visible)

    def clean(self):
        data = super().clean()
        if self.errors or "target" not in data:
            return data
        ns, pk = data["target"].split(":")
        other = (ns, int(pk))
        a,b = sorted((self.endpoint,other))
        existing = MaterialLink.objects.filter(source_namespace=a[0],source_id=a[1],target_namespace=b[0],target_id=b[1])
        if self.instance:
            existing = existing.exclude(pk=self.instance.pk)
        if existing.exists():
            raise forms.ValidationError("Связь уже существует")
        self.link = self.instance or MaterialLink()
        self.link.source_namespace,self.link.source_id = a
        self.link.target_namespace,self.link.target_id = b
        self.link.source_description,self.link.target_description = (data.get("description",""),data.get("reverse_description","")) if a == self.endpoint else (data.get("reverse_description",""),data.get("description",""))
        self.link.position = data.get("position",0)
        self.link.visible = data.get("visible",False)
        self.link.full_clean()
        return data


@permission_required("relations.view_revisionrecord", raise_exception=True)
@require_http_methods(["GET","POST"])
def link_editor(request, namespace, material_id, link_id=None):
    if namespace not in MODELS:
        raise Http404
    model = apps.get_model(namespace, MODELS[namespace])
    material = get_object_or_404(model, pk=material_id)
    if not request.user.has_perm(f"{namespace}.view_{model._meta.model_name}") or not (request.user.has_perm("relations.validate_revisionrecord") or request.user.has_perm("relations.manage_material_visibility")):
        raise PermissionDenied
    instance = get_object_or_404(material_links(namespace, material), pk=link_id) if link_id is not None else None
    permission = "change" if instance else "add"
    if not request.user.has_perm(f"relations.{permission}_materiallink"):
        raise PermissionDenied
    if request.method == "POST" and request.POST.get("action") == "delete":
        if not instance or not request.user.has_perm("relations.delete_materiallink"):
            raise PermissionDenied
        instance.delete()
        return redirect("pulse_material_card", namespace=namespace, material_id=material.pk)
    form = LinkForm(request.POST if request.method == "POST" else None, namespace=namespace, material=material, instance=instance)
    if request.method == "POST" and form.is_valid():
        from django.db import IntegrityError, transaction
        try:
            with transaction.atomic():
                form.link.save()
        except IntegrityError:
            form.add_error(None, "Связь уже существует")
        else:
            return redirect("pulse_material_card", namespace=namespace, material_id=material.pk)
    return render(request,"relations/link_edit.html",dict(form=form,material=material,namespace=namespace,link=instance))
