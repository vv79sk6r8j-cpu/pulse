from wagtail.admin.ui.tables import Column

class MaterialColumns:
    """Shared Russian column labels without changing persisted status values."""
    list_filter = {"published": ["exact"], "visibility": ["exact"], "clinical_blocked": ["exact"]}
    search_backend_name = None
    search_fields = ["title", "slug", "description"]
    list_display = [
        Column("id", label="ID", sort_key="id"),
        Column("title", label="Название", sort_key="title"),
        Column("slug", label="URL-идентификатор", sort_key="slug"),
        Column("effective_status_label", label="Статус"),
        "material_card_link",
    ]
