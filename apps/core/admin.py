from django.apps import apps
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Section

admin.site.register(User, UserAdmin)

@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = ("title", "key", "enabled", "show_in_navigation", "position")
    list_editable = ("enabled", "show_in_navigation", "position")


class SystemReadOnlyAdmin(admin.ModelAdmin):
    list_display = ("pk", "__str__")
    list_per_page = 50
    actions = None

    def has_module_permission(self, request):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


# Keep editorial workflows in TWIX; this registry is for inspection only.
SYSTEM_MODELS = {
    "clinical_content": [
        "Article"
    ],
    "calculators": [
        "Calculator",
        "CalculatorArtifact",
        "CandidateBuildRequest"
    ],
    "documents": [
        "Document"
    ],
    "pocus": [
        "Protocol"
    ],
    "references": [
        "Reference",
        "ICD10Dataset",
        "ICD10Identity",
        "ICD10Node",
        "KESDataset",
        "KESEntry",
        "KESGroup",
        "KESRegion"
    ],
    "relations": [
        "ArticleCalculatorLink",
        "MaterialBlockEvent",
        "MaterialVisibilityEvent",
        "RevisionEvent",
        "RevisionRecord",
        "SlugHistory"
    ],
    "banners": [
        "BannersSettings"
    ],
    "stories": [
        "StoriesSettings"
    ],
    "surveys": [
        "SurveysSettings"
    ],
    "feedback": [
        "FeedbackSettings"
    ],
    "billing": [
        "BillingSettings"
    ]
}

for app_label, model_names in SYSTEM_MODELS.items():
    for model_name in model_names:
        admin.site.register(apps.get_model(app_label, model_name), SystemReadOnlyAdmin)

admin.site.site_header = "PULSE — Системное администрирование"
admin.site.site_title = "PULSE System"
admin.site.index_title = "Управление системой"
