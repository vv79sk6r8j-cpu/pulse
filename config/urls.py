from django.urls import include, path
from django.contrib import admin
from wagtail.admin import urls as wagtailadmin_urls
from wagtail.documents import urls as wagtaildocs_urls
from wagtail import urls as wagtail_urls
from apps.home.views import health
from apps.core.sections.views import section_page, material_page
from apps.references.views import icd10_nodes, icd10_detail
from apps.search.views import search_page
from apps.surveys.views import vote
from apps.core.communication_events import record_event
from apps.feedback.views import submit as feedback_submit
from apps.favorites.views import favorites
from apps.core.wagtail_hooks import pulse_personal_view
urlpatterns = [
    path("twix/account/", pulse_personal_view, name="pulse_account"),
    path('favorites/api/', favorites, name='favorites-api'),
    path('feedback/<str:kind>/', feedback_submit, name='feedback-submit'),
    path('communications/<str:module>/<int:pk>/event/', record_event),
    path('surveys/<int:pk>/vote/', vote, name='survey-vote'),
    path("search/", search_page, name="public-search"),
    path("references/icd-10/api/nodes/", icd10_nodes, name="icd10-nodes"),
    path("references/icd-10/api/detail/", icd10_detail, name="icd10-detail"),
    path("health/", health),
    path("twix/system/", admin.site.urls),
    path("twix/", include(wagtailadmin_urls)),
    path("media-documents/", include(wagtaildocs_urls)),
    path("", section_page, {"key": "home"}, name="section-home"),
    path("theory/", section_page, {"key": "clinical_content"}, name="section-clinical_content"),
    path("calculators/", section_page, {"key": "calculators"}, name="section-calculators"),
    path("pocus/", section_page, {"key": "pocus"}, name="section-pocus"),
    path("documents/", section_page, {"key": "documents"}, name="section-documents"),
    path("references/", section_page, {"key": "references"}, name="section-references"),
    path("calculators/<slug:slug>/", material_page, {"key":"calculators"}, name="material-calculators"),
    path("theory/<slug:slug>/", material_page, {"key":"clinical_content"}, name="material-clinical_content"),
    path("documents/<slug:slug>/", material_page, {"key":"documents"}, name="material-documents"),
    path("pocus/<slug:slug>/", material_page, {"key":"pocus"}, name="material-pocus"),
    path("references/<slug:slug>/", material_page, {"key":"references"}, name="material-references"),
    path("", include(wagtail_urls)),
]
