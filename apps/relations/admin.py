from django.contrib import admin
from django import forms
from .models import MaterialLink


class MaterialLinkForm(forms.ModelForm):
    class Meta:
        model = MaterialLink
        fields = "__all__"

    def clean(self):
        data = super().clean()
        a = (data.get("source_namespace"), data.get("source_id"))
        b = (data.get("target_namespace"), data.get("target_id"))
        if all(x is not None for x in (*a, *b)) and a > b:
            data["source_namespace"], data["source_id"] = b
            data["target_namespace"], data["target_id"] = a
            data["source_description"], data["target_description"] = data.get("target_description", ""), data.get("source_description", "")
        return data


@admin.register(MaterialLink)
class MaterialLinkAdmin(admin.ModelAdmin):
    form = MaterialLinkForm
    list_display = ("source_namespace", "source_id", "target_namespace", "target_id", "position", "visible")
    list_filter = ("source_namespace", "target_namespace", "visible")
    search_fields = ("=source_id", "=target_id", "source_description", "target_description")
    ordering = ("position", "pk")
