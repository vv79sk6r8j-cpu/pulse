from django.apps import apps
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin, GroupAdmin
from django.contrib.auth.models import Group, Permission
from .models import User, Section

class SuperuserOnlyMixin:
    def has_module_permission(self, request):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser


from django import forms
from django.conf import settings
from zoneinfo import available_timezones


from .users.avatar import validate_avatar


class SystemProfileForm(forms.ModelForm):
    def clean_avatar(self):
        return validate_avatar(self.cleaned_data.get("avatar"))

    preferred_language = forms.ChoiceField(label="Предпочтительный язык", required=False,
        choices=[("", "По умолчанию")] + list(settings.LANGUAGES))
    current_time_zone = forms.ChoiceField(label="Текущий часовой пояс", required=False,
        choices=[("", "По умолчанию")] + [(zone, zone) for zone in sorted(available_timezones())])

    class Meta:
        model = apps.get_model("wagtailusers", "UserProfile")
        exclude = ("dismissibles",)


class WagtailProfileInline(admin.StackedInline):
    form = SystemProfileForm
    exclude = ("dismissibles",)
    model = apps.get_model("wagtailusers", "UserProfile")
    fk_name = "user"
    verbose_name = "Профиль и предпочтения TWIX"
    verbose_name_plural = "Профиль и предпочтения TWIX"
    extra = 1
    max_num = 1
    can_delete = False


from .users.profile_choices import ProfileChoicesMixin
from django.contrib.auth.forms import UserChangeForm, UserCreationForm

class SystemUserChangeForm(ProfileChoicesMixin, UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = User

class SystemUserCreationForm(ProfileChoicesMixin, UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User

@admin.register(User)
class SystemUserAdmin(SuperuserOnlyMixin, UserAdmin):
    form = SystemUserChangeForm
    add_form = SystemUserCreationForm
    add_fieldsets = UserAdmin.add_fieldsets + (("Профиль", {"fields": ("last_name", "first_name", "patronymic", "gender", "email", "phone", "telegram", "country", "region", "city", "workplace", "job_title", "specialty", "academic_degree")}),)
    list_display = ("id", "username", "last_name", "first_name", "patronymic", "email", "is_active", "is_staff", "is_superuser", "last_login")
    search_fields = ("username", "email", "first_name", "last_name", "patronymic", "phone", "telegram")

    def get_search_results(self, request, queryset, search_term):
        results, distinct = super().get_search_results(request, queryset, search_term)
        term = search_term.strip()
        if term.isascii() and term.isdecimal() and len(term) <= 18:
            results = results | queryset.filter(pk=int(term))
        return results, distinct

    list_filter = ("is_active", "is_staff", "is_superuser", "groups")
    list_select_related = False
    inlines = (WagtailProfileInline,)
    fieldsets = tuple((name, {**options, "fields": ("last_name", "first_name", "patronymic", "gender", "email", "phone", "telegram", "country", "region", "city", "workplace", "job_title", "specialty", "academic_degree")}) if options.get("fields") == ("first_name", "last_name", "email") else (name, options) for name, options in UserAdmin.fieldsets)

    def get_inlines(self, request, obj=None):
        return self.inlines if obj is not None else ()


admin.site.unregister(Group)


@admin.register(Group)
class SystemGroupAdmin(SuperuserOnlyMixin, GroupAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Section)
class SectionAdmin(SuperuserOnlyMixin, admin.ModelAdmin):
    list_display = ("title", "key", "enabled", "show_in_navigation", "position")
    list_editable = ("enabled", "show_in_navigation", "position")
    search_fields = ("title", "key")
    list_filter = ("enabled", "show_in_navigation")
    def get_readonly_fields(self, request, obj=None):
        return ("key",) if obj else ()

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return False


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


class SystemSettingsAdmin(SystemReadOnlyAdmin):
    list_display = ("pk", "enabled")
    fields = ("enabled",)

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser


class MaterialInspectionAdmin(SystemReadOnlyAdmin):
    list_display = ("title", "slug", "published", "visibility", "clinical_blocked")
    search_fields = ("title", "slug", "legacy_key")
    list_filter = ("published", "visibility", "clinical_blocked")


@admin.register(Permission)
class PermissionInspectionAdmin(SystemReadOnlyAdmin):
    list_display = ("name", "codename", "content_type")
    search_fields = ("name", "codename", "content_type__app_label", "content_type__model")
    list_filter = ("content_type__app_label",)
    list_select_related = ("content_type",)


# Localize the admin index without changing model metadata or migrations.
APP_LABELS = {"core":"Ядро","clinical_content":"Клинические материалы","calculators":"Калькуляторы","documents":"Документы","pocus":"POCUS","references":"Справочники","relations":"Связи и редакции","banners":"Баннеры","stories":"Stories","surveys":"Опросы","feedback":"Обратная связь","billing":"Оплаты и подписки"}
MODEL_LABELS = {("core", "User"): "Пользователи", ("core", "Section"): "Разделы сайта", ("auth", "Group"): "Группы и роли", ("auth", "Permission"): "Права доступа"}
APP_LABELS.update({"auth": "Роли и права", "taggit": "Теги", "wagtaildocs": "Файлы Wagtail", "wagtailimages": "Изображения Wagtail"})
MODEL_LABELS.update({("taggit", "Tag"): "Теги", ("wagtaildocs", "Document"): "Файлы", ("wagtailimages", "Image"): "Изображения"})
admin.site.register(apps.get_model("clinical_content", "Article"), MaterialInspectionAdmin)
MODEL_LABELS[("clinical_content", "Article")] = "Статьи"
admin.site.register(apps.get_model("calculators", "Calculator"), MaterialInspectionAdmin)
MODEL_LABELS[("calculators", "Calculator")] = "Шкалы и калькуляторы"
admin.site.register(apps.get_model("documents", "Document"), MaterialInspectionAdmin)
MODEL_LABELS[("documents", "Document")] = "Документы PULSE"
admin.site.register(apps.get_model("pocus", "Protocol"), MaterialInspectionAdmin)
MODEL_LABELS[("pocus", "Protocol")] = "Протоколы POCUS"
admin.site.register(apps.get_model("references", "Reference"), MaterialInspectionAdmin)
MODEL_LABELS[("references", "Reference")] = "Справочники"
admin.site.register(apps.get_model("calculators", "CalculatorArtifact"), type("CalculatorArtifactInspectionAdmin", (SystemReadOnlyAdmin,), {"list_display": ["calculator","git_commit","ci_run","created_at"], "search_fields": ["calculator__title","git_commit","sha256"], "list_filter": ["created_at"]}))
MODEL_LABELS[("calculators", "CalculatorArtifact")] = "Артефакты сборок"
admin.site.register(apps.get_model("calculators", "CandidateBuildRequest"), type("CandidateBuildRequestInspectionAdmin", (SystemReadOnlyAdmin,), {"list_display": ["revision","request_id","updated_at"], "search_fields": ["request_id","source_sha256"], "list_filter": ["updated_at"]}))
MODEL_LABELS[("calculators", "CandidateBuildRequest")] = "Запросы на сборку"
admin.site.register(apps.get_model("references", "ICD10Dataset"), type("ICD10DatasetInspectionAdmin", (SystemReadOnlyAdmin,), {"list_display": ["source_edition","effective_date","imported_at"], "search_fields": ["source_edition","source_sha256"], "list_filter": ["effective_date"]}))
MODEL_LABELS[("references", "ICD10Dataset")] = "Наборы МКБ-10"
admin.site.register(apps.get_model("references", "ICD10Identity"), type("ICD10IdentityInspectionAdmin", (SystemReadOnlyAdmin,), {"list_display": ["key"], "search_fields": ["key"], "list_filter": []}))
MODEL_LABELS[("references", "ICD10Identity")] = "Идентификаторы МКБ-10"
admin.site.register(apps.get_model("references", "ICD10Node"), type("ICD10NodeInspectionAdmin", (SystemReadOnlyAdmin,), {"list_display": ["code","title","kind","is_codable","dataset"], "search_fields": ["code","normalized_code","title"], "list_filter": ["kind","is_codable","dataset"]}))
MODEL_LABELS[("references", "ICD10Node")] = "Коды МКБ-10"
admin.site.register(apps.get_model("references", "KESDataset"), type("KESDatasetInspectionAdmin", (SystemReadOnlyAdmin,), {"list_display": ["region","year","source_edition","imported_at"], "search_fields": ["source_edition","region__title"], "list_filter": ["year","region"]}))
MODEL_LABELS[("references", "KESDataset")] = "Наборы КЭС"
admin.site.register(apps.get_model("references", "KESEntry"), type("KESEntryInspectionAdmin", (SystemReadOnlyAdmin,), {"list_display": ["code","title","group"], "search_fields": ["code","normalized_code","title"], "list_filter": []}))
MODEL_LABELS[("references", "KESEntry")] = "Коды КЭС"
admin.site.register(apps.get_model("references", "KESGroup"), type("KESGroupInspectionAdmin", (SystemReadOnlyAdmin,), {"list_display": ["title","profile","age_group","dataset"], "search_fields": ["title","key"], "list_filter": ["profile","age_group"]}))
MODEL_LABELS[("references", "KESGroup")] = "Группы КЭС"
admin.site.register(apps.get_model("references", "KESRegion"), type("KESRegionInspectionAdmin", (SystemReadOnlyAdmin,), {"list_display": ["code","title","enabled"], "search_fields": ["code","title"], "list_filter": ["enabled"]}))
MODEL_LABELS[("references", "KESRegion")] = "Регионы КЭС"
admin.site.register(apps.get_model("relations", "ArticleCalculatorLink"), type("ArticleCalculatorLinkInspectionAdmin", (SystemReadOnlyAdmin,), {"list_display": ["article","calculator","visible","position"], "search_fields": ["article__title","calculator__title"], "list_filter": ["visible"]}))
MODEL_LABELS[("relations", "ArticleCalculatorLink")] = "Связи статей и калькуляторов"
admin.site.register(apps.get_model("relations", "MaterialBlockEvent"), type("MaterialBlockEventInspectionAdmin", (SystemReadOnlyAdmin,), {"list_display": ["namespace","material_id","actor","created_at"], "search_fields": ["reason"], "list_filter": ["namespace","created_at"]}))
MODEL_LABELS[("relations", "MaterialBlockEvent")] = "События клинической блокировки"
admin.site.register(apps.get_model("relations", "MaterialVisibilityEvent"), type("MaterialVisibilityEventInspectionAdmin", (SystemReadOnlyAdmin,), {"list_display": ["namespace","material_id","previous_visibility","new_visibility","created_at"], "search_fields": ["reason"], "list_filter": ["namespace","new_visibility"]}))
MODEL_LABELS[("relations", "MaterialVisibilityEvent")] = "Изменения видимости"
admin.site.register(apps.get_model("relations", "RevisionEvent"), type("RevisionEventInspectionAdmin", (SystemReadOnlyAdmin,), {"list_display": ["revision","previous_status","new_status","actor","created_at"], "search_fields": ["comment","revision__version"], "list_filter": ["new_status","created_at"]}))
MODEL_LABELS[("relations", "RevisionEvent")] = "История редакций"
admin.site.register(apps.get_model("relations", "RevisionRecord"), type("RevisionRecordInspectionAdmin", (SystemReadOnlyAdmin,), {"list_display": ["namespace","material_id","version","status","updated_at"], "search_fields": ["version","changelog_internal","changelog_public"], "list_filter": ["namespace","status"]}))
MODEL_LABELS[("relations", "RevisionRecord")] = "Редакции материалов"
admin.site.register(apps.get_model("relations", "SlugHistory"), type("SlugHistoryInspectionAdmin", (SystemReadOnlyAdmin,), {"list_display": ["namespace","slug","material_id"], "search_fields": ["slug"], "list_filter": ["namespace"]}))
MODEL_LABELS[("relations", "SlugHistory")] = "История адресов"
admin.site.register(apps.get_model("banners", "BannersSettings"), SystemSettingsAdmin)
MODEL_LABELS[("banners", "BannersSettings")] = "Настройки баннеров"
admin.site.register(apps.get_model("stories", "StoriesSettings"), SystemSettingsAdmin)
MODEL_LABELS[("stories", "StoriesSettings")] = "Настройки Stories"
admin.site.register(apps.get_model("surveys", "SurveysSettings"), SystemSettingsAdmin)
MODEL_LABELS[("surveys", "SurveysSettings")] = "Настройки опросов"
admin.site.register(apps.get_model("feedback", "FeedbackSettings"), SystemSettingsAdmin)
MODEL_LABELS[("feedback", "FeedbackSettings")] = "Настройки обратной связи"
admin.site.register(apps.get_model("billing", "BillingSettings"), SystemSettingsAdmin)
MODEL_LABELS[("billing", "BillingSettings")] = "Настройки оплат и подписок"

from django.contrib.admin import AdminSite
from types import MethodType


def localized_app_list(self, request, app_label=None):
    app_list = AdminSite.get_app_list(self, request, None if app_label == "core" else app_label)
    for app in app_list:
        app["name"] = APP_LABELS.get(app["app_label"], app["name"])
        for model in app["models"]:
            model["name"] = MODEL_LABELS.get(
                (app["app_label"], model["object_name"]), model["name"]
            )
        app["models"].sort(key=lambda model: model["name"])
    # Keep native model URLs intact; use the same grouping on the index and core page.
    if app_label in (None, "core"):
        core = next((app for app in app_list if app["app_label"] == "core"), None)
        auth = next((app for app in app_list if app["app_label"] == "auth"), None)
        if core and auth:
            core["models"].extend(auth["models"])
            app_list.remove(auth)
            order = {"User": 0, "Group": 1, "Permission": 2, "Section": 3}
            core["models"].sort(key=lambda model: order.get(model["object_name"], 99))
    if app_label == "core":
        app_list = [app for app in app_list if app["app_label"] == "core"]
    order = ("core", "auth", "clinical_content", "calculators", "pocus", "documents",
             "references", "relations", "banners", "stories", "surveys", "feedback",
             "billing", "wagtaildocs", "wagtailimages", "taggit")
    rank = {label: index for index, label in enumerate(order)}
    return sorted(app_list, key=lambda app: (rank.get(app["app_label"], 99), app["name"]))


# Include immutable database identifiers in every registered system admin.
from django.contrib.admin.utils import flatten_fieldsets
def install_identifier_fields(model_admin):
    original_list = model_admin.get_list_display
    original_readonly = model_admin.get_readonly_fields
    original_fieldsets = model_admin.get_fieldsets

    def get_list_display(self, request):
        fields = tuple(original_list(request))
        return fields if "pk" in fields or model_admin.model._meta.pk.name in fields else ("pk",) + fields

    def get_readonly_fields(self, request, obj=None):
        fields = tuple(original_readonly(request, obj))
        return fields + ("pk",) if obj is not None and "pk" not in fields and model_admin.model._meta.pk.name not in fields else fields

    def get_fieldsets(self, request, obj=None):
        fieldsets = original_fieldsets(request, obj)
        if obj is not None and not {"pk", model_admin.model._meta.pk.name}.intersection(flatten_fieldsets(fieldsets)):
            return ((None, {"fields": ("pk",)}),) + tuple(fieldsets)
        return fieldsets

    model_admin.get_list_display = MethodType(get_list_display, model_admin)
    model_admin.get_readonly_fields = MethodType(get_readonly_fields, model_admin)
    model_admin.get_fieldsets = MethodType(get_fieldsets, model_admin)

for model_admin in admin.site._registry.values():
    install_identifier_fields(model_admin)

admin.site.get_app_list = MethodType(localized_app_list, admin.site)
admin.site.site_header = "PULSE — Системное администрирование"
admin.site.site_title = "PULSE System"
admin.site.index_title = "Управление системой"
admin.site.site_url = "/"
admin.site.enable_nav_sidebar = True
