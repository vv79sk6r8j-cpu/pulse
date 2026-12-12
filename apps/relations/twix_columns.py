from wagtail.admin.ui.tables import Column
from wagtail.snippets.views.snippets import IndexView
from django import forms


class MaterialFilterForm(forms.Form):
    published = forms.ChoiceField(label="Опубликовано", required=False, choices=[("", "Все"), ("1", "Да"), ("0", "Нет")])
    visibility = forms.ChoiceField(label="Видимость", required=False, choices=[("", "Все"), ("normal", "Обычная"), ("hidden", "Скрытая"), ("archived", "Архивная")])
    clinical_blocked = forms.ChoiceField(label="Клиническая блокировка", required=False, choices=[("", "Все"), ("1", "Да"), ("0", "Нет")])


class MaterialIndexView(IndexView):
    template_name = "relations/material_index.html"

    def get_template_names(self):
        if getattr(self, "is_searching", False) and self.request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return super().get_template_names()
        return ["relations/material_index.html"]

    def get_queryset(self):
        queryset = super().get_queryset()
        form = MaterialFilterForm(self.request.GET)
        if form.is_valid():
            for field, value in form.cleaned_data.items():
                if value:
                    queryset = queryset.filter(**{field: value if field == "visibility" else value == "1"})
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["pulse_filter_form"] = MaterialFilterForm(self.request.GET)
        context["pulse_filter_query"] = [(k, v) for k, values in self.request.GET.lists() if k not in ("published", "visibility", "clinical_blocked", "p", "page") for v in values]
        return context


class MaterialColumns:
    """Shared Russian column labels without changing persisted status values."""
    list_filter = None
    index_view_class = MaterialIndexView
    index_template_name = "relations/material_index.html"
    search_backend_name = None
    search_fields = ["title", "slug", "description"]
    list_display = [
        Column("id", label="ID", sort_key="id"),
        Column("title", label="Название", sort_key="title"),
        Column("slug", label="URL-идентификатор", sort_key="slug"),
        Column("effective_status_label", label="Статус"),
        "material_card_link",
    ]
