from django.urls import reverse
from wagtail import hooks
from wagtail.admin.menu import Menu, MenuItem, SubmenuMenuItem
from wagtail.admin.viewsets.model import ModelViewSet
from .models import Section

class SectionViewSet(ModelViewSet):
    model = Section
    icon = "list-ul"
    add_to_admin_menu = False
    menu_label = "Разделы платформы"
    list_display = ["title", "key", "enabled", "show_in_navigation", "position"]
    form_fields = ["key", "title", "description", "icon", "position", "enabled", "show_in_navigation"]

@hooks.register("register_admin_viewset")
def register_sections():
    return SectionViewSet("pulse_sections")

class PermissionMenuItem(MenuItem):
    def __init__(self, *args, permissions=(), **kwargs):
        self.permissions = permissions
        super().__init__(*args, **kwargs)
    def is_shown(self, request):
        return request.user.is_superuser or any(request.user.has_perm(p) for p in self.permissions)

@hooks.register("register_admin_menu_item")
def core_menu():
    items = [
        PermissionMenuItem("Разделы", reverse("pulse_sections:index"), name="pulse-sections", icon_name="list-ul", permissions=("core.view_section", "core.change_section")),
        PermissionMenuItem("Пользователи", reverse("pulse_users"), name="pulse-users", icon_name="user", permissions=("core.add_user","core.change_user","core.delete_user","core.view_user")),
        PermissionMenuItem("Роли", reverse("wagtailusers_groups:index"), name="pulse-roles", icon_name="group", permissions=("auth.add_group","auth.change_group","auth.delete_group","auth.view_group")),
        PermissionMenuItem("Права", reverse("pulse_permissions"), name="pulse-permissions", icon_name="lock", permissions=("auth.view_permission",)),
    ]
    return SubmenuMenuItem("Core", Menu(items=items), name="pulse-core", icon_name="cog", order=100)


@hooks.register("construct_main_menu")
def organize_pulse_menu(request, menu_items):
    # Reuse existing menu objects so their permission checks remain intact.
    by_name = {item.name: item for item in menu_items}
    def group(label, name, icon, order, children):
        visible = [item for item in children if item.is_shown(request)]
        if visible:
            menu_items.append(SubmenuMenuItem(label, Menu(items=visible),
                name=name, icon_name=icon, order=order))
    from wagtail.snippets.models import get_snippet_models
    labels = {"clinical_content": "Статьи", "calculators": "Шкалы и расчёты",
              "pocus": "POCUS", "documents": "Документы", "references": "Справочники"}
    content = []
    for app_label, label in labels.items():
        for model in get_snippet_models():
            if model._meta.app_label != app_label or (app_label == "references" and model._meta.model_name != "reference"):
                continue
            opts = model._meta
            content.append(PermissionMenuItem(label,
                reverse(f"wagtailsnippets_{opts.app_label}_{opts.model_name}:list"),
                name=f"pulse-content-{app_label}", icon_name="doc-full",
                permissions=(f"{app_label}.view_{opts.model_name}",
                             f"{app_label}.change_{opts.model_name}",
                             f"{app_label}.add_{opts.model_name}")))
    group("Контент", "pulse-content", "folder-open-inverse", 110, content)
    for label, name, icon, order, names in [
        ("Редакция", "pulse-editorial", "tasks", 120, ("pulse-create-material", "pulse-review")),
        ("Коммуникации", "pulse-communications", "mail", 130,
         ("pulse-communication-settings", "pulse-banners", "pulse-stories", "pulse-surveys", "pulse-feedback", "pulse-billing")),
        ("Медиатека", "pulse-media", "image", 140, ("images", "documents")),
    ]:
        children = [by_name[n] for n in names if n in by_name]
        for item in children:
            menu_items.remove(item)
        group(label, name, icon, order, children)
    if "pulse-core" in by_name:
        by_name["pulse-core"].label = "Система"
        by_name["pulse-core"].order = 990
    if request.user.is_superuser:
        menu_items.append(MenuItem("Django Admin", reverse("admin:index"),
            name="pulse-system-admin", icon_name="cog", order=995))

    # Move existing reference tools, preserving their permission checks.
    reference_urls = {
        "МКБ-10": [("pulse_icd10_records", "Записи"), ("pulse_icd10_import", "Импорт"), ("pulse_icd10_rights", "Права на источник"), ("pulse_icd10_codability", "Кодирование"), ("pulse_icd10_report", "Отчёт")],
        "КЭС": [("pulse_kes_records", "Записи"), ("pulse_kes_import", "Импорт")],
    }
    reference_groups = []
    for label, urls in reference_urls.items():
        children = []
        for route, title in urls:
            for item in list(menu_items):
                if getattr(item, "url", None) == reverse(route):
                    menu_items.remove(item)
                    item.label = title
                    if item.is_shown(request):
                        children.append(item)
        if label == "КЭС":
            for item in list(menu_items):
                if item.label in ("Регионы КЭС", "Регионы"):
                    menu_items.remove(item)
                    if item.is_shown(request):
                        item.label = "Регионы"
                        children.append(item)
        if children:
            reference_groups.append(SubmenuMenuItem(label, Menu(items=children),
                name="pulse-reference-" + ("icd10" if label == "МКБ-10" else "kes"), icon_name="list-ul"))
    group("Работа со справочниками", "pulse-reference-tools", "list-ul", 125, reference_groups)
    menu_items[:] = [item for item in menu_items if item.name not in ("explorer", "pages", "reports", "search")]
    request.pulse_menu_items = menu_items
    # Keep stock settings and reports until their remaining tools are audited.
    if content:
        menu_items[:] = [item for item in menu_items if item.name != "snippets"]


from django.templatetags.static import static
from django.utils.html import format_html
from django.template.loader import render_to_string
from django.db.models import Count

@hooks.register("insert_global_admin_css")
def twix_css():
    return format_html('<link rel="stylesheet" href="{}">', static("pulse/twix.css") + "?v=20261212-11")

from django.forms import Media

class PulseDashboardPanel:
    order = 10
    media = Media()

    def render_html(self, parent_context):
        from apps.relations.editorial import RevisionRecord
        from apps.relations.admin_views import MATERIAL_TYPES
        request = parent_context["request"]
        user = request.user
        rows = []
        material_rows = []
        from django.apps import apps
        from apps.relations.availability import material_availability
        totals = [0, 0, 0]
        available_ids = set()
        section_labels = {"clinical_content": "Статьи", "calculators": "Шкалы и расчёты", "pocus": "POCUS", "documents": "Документы", "references": "Справочники"}
        for namespace, (model, label) in MATERIAL_TYPES.items():
            if not user.has_perm(f"{namespace}.view_{model.lower()}"):
                continue
            counts_by_section = [0, 0, 0]
            for material in apps.get_model(namespace, model).objects.all().iterator():
                status = material.effective_status
                if status == "available" and material_availability(namespace, material.pk)["available"]:
                    index = 0
                    available_ids.add((namespace, material.pk))
                else:
                    index = 1 if status == "draft" else 2
                counts_by_section[index] += 1
            totals = [a + b for a, b in zip(totals, counts_by_section)]
            material_rows.append((section_labels.get(namespace, label), *counts_by_section))
        material_rows.append(("Всего", *totals))
        legacy_available = len(available_ids)
        if user.has_perm("relations.view_revisionrecord"):
            namespaces = [key for key, (model, label) in MATERIAL_TYPES.items()
                          if user.has_perm(f"{key}.view_{model.lower()}")]
            qs = RevisionRecord.objects.filter(namespace__in=namespaces)
            if not (user.is_superuser or user.has_perm("relations.validate_revisionrecord") or user.has_perm("relations.manage_material_visibility")):
                qs = qs.filter(author=user)
            counts = dict(qs.order_by().values_list("status").annotate(total=Count("pk")))
            rows = [(key, label, counts.get(key, 0)) for key, label in RevisionRecord.Status.choices]
            published_ids = set(qs.filter(status="published").values_list("namespace", "material_id"))
            legacy_available = len(available_ids - published_ids)
        can_open_queue = all(user.has_perm(p) for p in ("relations.view_revisionrecord", "relations.change_revisionrecord", "relations.validate_revisionrecord"))
        from apps.feedback.wagtail_hooks import is_feedback_admin
        from apps.feedback.models import FeedbackSubmission
        show_feedback = is_feedback_admin(user)
        feedback_count = FeedbackSubmission.objects.exclude(status="closed").count() if show_feedback else 0
        return render_to_string("core/twix_dashboard.html", {"dashboard_environment": "DEV" if request.get_host().split(":")[0] == "dev.pulse-air.ru" else "", "dashboard_user": user, "dashboard_roles": list(user.groups.order_by("name").values_list("name", flat=True)), "legacy_available": legacy_available, "dashboard_profile": UserProfile.get_for_user(user), "rows": rows, "material_rows": material_rows, "can_open_queue": can_open_queue, "show_feedback": show_feedback, "feedback_count": feedback_count}, request=request)

@hooks.register("construct_homepage_panels")
def pulse_dashboard(request, panels):
    panels[:] = [PulseDashboardPanel()]


# Personal data uses the same User model as Django Admin.
from django import forms
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.shortcuts import render, redirect
from django.urls import path
from django.views.decorators.http import require_http_methods

from .users.profile_choices import ProfileChoicesMixin

from wagtail.users.models import UserProfile
from .users.avatar import validate_avatar


class PulseAvatarForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ("avatar",)
        labels = {"avatar": "Фотография профиля"}
        help_texts = {"avatar": "JPEG, PNG или WebP, до 5 МБ, до 4096 × 4096 пикселей."}

    def clean_avatar(self):
        return validate_avatar(self.cleaned_data.get("avatar"))


class PulsePersonalForm(ProfileChoicesMixin, forms.ModelForm):
    class Meta:
        model = get_user_model()
        fields = ("last_name", "first_name", "patronymic", "email", "gender", "phone",
                  "telegram", "workplace", "job_title", "specialty",
                  "academic_degree", "country", "region", "city")

@require_http_methods(["GET", "POST"])
def pulse_personal_view(request):
    from django.core.exceptions import PermissionDenied
    from django.contrib.auth.forms import PasswordChangeForm
    from django.contrib.auth import update_session_auth_hash
    if not request.user.is_authenticated or not request.user.has_perm("wagtailadmin.access_admin"):
        raise PermissionDenied
    password_action = request.method == "POST" and request.POST.get("action") == "password"
    password_form = PasswordChangeForm(request.user, request.POST if password_action else None)
    if password_action and password_form.is_valid():
        user = password_form.save()
        update_session_auth_hash(request, user)
        messages.success(request, "Пароль изменён.")
        return redirect("wagtailadmin_account")
    form = PulsePersonalForm(request.POST if request.method == "POST" and not password_action else None,
                             instance=request.user)
    profile = UserProfile.get_for_user(request.user)
    avatar_form = PulseAvatarForm(request.POST if request.method == "POST" and not password_action else None,
                                  request.FILES if request.method == "POST" else None,
                                  instance=profile)
    if request.method == "POST" and not password_action:
        personal_valid = form.is_valid()
        avatar_valid = avatar_form.is_valid()
    else:
        personal_valid = avatar_valid = False
    if personal_valid and avatar_valid:
        from django.db import transaction
        with transaction.atomic():
            form.save()
            avatar_form.save()
        messages.success(request, "Персональные данные сохранены.")
        return redirect("wagtailadmin_account")
    return render(request, "core/twix_personal.html", {"form": form, "avatar_form": avatar_form, "profile": profile, "password_form": password_form})

@hooks.register("register_admin_urls")
def pulse_personal_urls():
    return [path("personal/", lambda request: redirect("wagtailadmin_account"), name="pulse_personal")]

@hooks.register("register_admin_menu_item")
def pulse_personal_menu():
    return MenuItem("Мой профиль", reverse("wagtailadmin_account"), name="pulse-personal",
                    icon_name="user", order=980)


@require_http_methods(["GET"])
def pulse_search_view(request):
    from django.core.exceptions import PermissionDenied
    from apps.relations.chooser import material_search
    import json
    if not request.user.has_perm("relations.view_revisionrecord"):
        raise PermissionDenied
    query = request.GET.get("q", "").strip()[:200]
    results = json.loads(material_search(request).content)["results"] if query else []
    return render(request, "core/twix_search.html", {"query": query, "results": results})

@hooks.register("register_admin_urls")
def pulse_search_urls():
    return [path("pulse-search/", pulse_search_view, name="pulse_twix_search")]

@hooks.register("register_admin_menu_item")
def pulse_search_menu():
    return PermissionMenuItem("Поиск по PULSE", reverse("pulse_twix_search"),
        name="pulse-search", icon_name="search", order=5,
        permissions=("relations.view_revisionrecord",))


@hooks.register("insert_global_admin_js")
def twix_branding_script():
    return format_html('<script defer src="{}"></script>', static("pulse/twix-branding.js") + "?v=20261212-11")


@require_http_methods(["GET"])
def pulse_permissions_view(request):
    from django.contrib.auth.models import Permission
    from django.core.exceptions import PermissionDenied
    from django.db.models import Q
    if not request.user.has_perm("auth.view_permission"):
        raise PermissionDenied
    query = request.GET.get("q", "").strip()[:200]
    permissions = Permission.objects.select_related("content_type").order_by("content_type__app_label", "content_type__model", "codename")
    if query:
        permissions = permissions.filter(Q(name__icontains=query) | Q(codename__icontains=query) | Q(content_type__app_label__icontains=query) | Q(content_type__model__icontains=query))
    from django.core.paginator import Paginator
    page = Paginator(permissions, 50).get_page(request.GET.get("page"))
    return render(request, "core/twix_permissions.html", {"page": page, "query": query})

@hooks.register("register_admin_urls")
def pulse_permission_urls():
    return [path("permissions/", pulse_permissions_view, name="pulse_permissions")]


@require_http_methods(["GET"])
def pulse_users_view(request):
    from django.core.exceptions import PermissionDenied
    from django.core.paginator import Paginator
    from django.db.models import Q
    if not request.user.has_perm("core.view_user"):
        if any(request.user.has_perm("core." + action + "_user") for action in ("add", "change", "delete")):
            return redirect("wagtailusers_users:index")
        raise PermissionDenied
    query = request.GET.get("q", "").strip()[:200]
    users = get_user_model().objects.order_by("pk")
    if query:
        condition = Q(username__icontains=query) | Q(last_name__icontains=query) | Q(first_name__icontains=query) | Q(patronymic__icontains=query) | Q(email__icontains=query)
        # Full-name searches match each word against any name component.
        words = query.split()
        if len(words) > 1:
            full_name = Q()
            for word in words:
                full_name &= (Q(last_name__icontains=word) | Q(first_name__icontains=word) | Q(patronymic__icontains=word))
            condition |= full_name
        if query.isascii() and query.isdecimal() and len(query) <= 18:
            condition |= Q(pk=int(query))
        users = users.filter(condition)
    page = Paginator(users, 50).get_page(request.GET.get("page"))
    return render(request, "core/twix_users.html", {"page": page, "query": query})

@hooks.register("register_admin_urls")
def pulse_users_urls():
    return [path("pulse-users/", pulse_users_view, name="pulse_users")]

@hooks.register("register_admin_menu_item")
def communication_settings_menu():
    return PermissionMenuItem("Настройки коммуникаций", reverse("pulse_communication_settings"), name="pulse-communication-settings", icon_name="cog", permissions=tuple(f"{app}.change_{app}settings" for app in ("banners","stories","surveys","feedback")))

@require_http_methods(["GET", "POST"])
def communication_settings_view(request):
    from django.apps import apps
    from django.core.exceptions import PermissionDenied
    from django.db import transaction
    modules = []
    for app, label in (("banners","Баннеры"),("stories","Сторис"),("surveys","Опросы"),("feedback","Обратная связь")):
        if request.user.has_perm(f"{app}.change_{app}settings"):
            model = apps.get_model(app, app + "settings")
            modules.append((app, label, model.load()))
    if not modules:
        raise PermissionDenied
    if request.method == "POST":
        with transaction.atomic():
            for app, label, setting in modules:
                setting.enabled = request.POST.get(app) == "on"
                setting.save(update_fields=["enabled"])
        messages.success(request, "Настройки сохранены.")
        return redirect("pulse_communication_settings")
    return render(request, "core/communication_settings.html", {"modules": modules})

@hooks.register("register_admin_urls")
def communication_settings_urls():
    return [path("communications/settings/", communication_settings_view, name="pulse_communication_settings")]

