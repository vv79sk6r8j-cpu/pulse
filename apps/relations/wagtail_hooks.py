from django.urls import path
from wagtail import hooks
from .admin_views import compare_view, review_view

@hooks.register("register_admin_urls")
def revision_urls():
    return [path("revisions/<int:revision_id>/review/", review_view, name="pulse_revision_review"), path("revisions/<str:namespace>/<int:material_id>/compare/", compare_view, name="pulse_revision_compare")]
