from django.urls import path
from .chooser import material_search
from .preview import preview_view
from wagtail import hooks
from .admin_views import publish_view, compare_view, review_view, review_queue, block_view, unblock_view, visibility_view, archive_view, restore_view, restore_publish_view, material_card, draft_edit_view, draft_create_view, review_changelog_view, material_create_view

@hooks.register("register_admin_urls")
def revision_urls():
    return [path('revisions/<int:revision_id>/publish/', publish_view, name='pulse_revision_publish'), path('revisions/<int:revision_id>/preview/', preview_view, name='pulse_revision_preview'), path('materials/search/', material_search, name='pulse_material_search'), path('materials/create/', material_create_view, name='pulse_material_create'), path('revisions/<int:revision_id>/changelog/', review_changelog_view, name='pulse_review_changelog'), path('revisions/<int:revision_id>/edit/', draft_edit_view, name='pulse_draft_edit'), path('materials/<str:namespace>/<int:material_id>/create-revision/', draft_create_view, name='pulse_draft_create'), path('materials/<str:namespace>/<int:material_id>/', material_card, name='pulse_material_card'), path('materials/<str:namespace>/<int:material_id>/restore/', restore_view, name='pulse_material_restore'), path('revisions/<int:revision_id>/restore-publish/', restore_publish_view, name='pulse_restore_publish'), path('materials/<str:namespace>/<int:material_id>/archive/', archive_view, name='pulse_material_archive'), path('materials/<str:namespace>/<int:material_id>/visibility/', visibility_view, name='pulse_material_visibility'), path('revisions/<int:revision_id>/unblock/', unblock_view, name='pulse_material_unblock'), path('materials/<str:namespace>/<int:material_id>/block/', block_view, name='pulse_material_block'), path("revisions/queue/", review_queue, name="pulse_review_queue"), path("revisions/<int:revision_id>/review/", review_view, name="pulse_revision_review"), path("revisions/<str:namespace>/<int:material_id>/compare/", compare_view, name="pulse_revision_compare")]

from django.urls import reverse
from wagtail.admin.menu import MenuItem

class ReviewMenuItem(MenuItem):
    def is_shown(self, request):
        return request.user.has_perms(("relations.view_revisionrecord","relations.change_revisionrecord","relations.validate_revisionrecord"))

@hooks.register("register_admin_menu_item")
def review_menu():
    return ReviewMenuItem("Клиническая валидация",reverse("pulse_review_queue"),name="pulse-review",icon_name="tasks",order=350)


class CreateMaterialMenuItem(MenuItem):
    def is_shown(self, request):
        from .admin_views import MATERIAL_TYPES
        return request.user.has_perms(("relations.view_revisionrecord","relations.add_revisionrecord")) and any(request.user.has_perm(f"{key}.add_{model.lower()}") for key,(model,label) in MATERIAL_TYPES.items())

@hooks.register("register_admin_menu_item")
def create_material_menu():
    return CreateMaterialMenuItem("Создать материал",reverse("pulse_material_create"),name="pulse-create-material",icon_name="plus",order=340)

from django.templatetags.static import static
from django.utils.html import format_html

@hooks.register("insert_global_admin_js")
def material_chooser_js():
    return format_html('<script src="{}" data-search-url="{}" defer></script>', static("relations/material-chooser.js"), reverse("pulse_material_search"))


from .link_admin import link_editor

@hooks.register("register_admin_urls")
def link_urls():
    return [
        path("materials/<str:namespace>/<int:material_id>/links/add/", link_editor, name="pulse_link_add"),
        path("materials/<str:namespace>/<int:material_id>/links/<int:link_id>/", link_editor, name="pulse_link_edit"),
    ]
