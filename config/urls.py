from django.urls import include, path
from django.contrib import admin
from wagtail.admin import urls as wagtailadmin_urls
from wagtail.documents import urls as wagtaildocs_urls
from wagtail import urls as wagtail_urls
from apps.home.views import health
from apps.core.sections.views import section_page
urlpatterns = [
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
    path("theory/pe/", section_page, {"key": "clinical_content", "page": "PE"}),
    path("calculators/gcs/", section_page, {"key": "calculators", "page": "GCS"}),
    path("calculators/rass/", section_page, {"key": "calculators", "page": "RASS"}),
    path("calculators/qsofa/", section_page, {"key": "calculators", "page": "qSOFA"}),
    path("calculators/asa/", section_page, {"key": "calculators", "page": "ASA"}),
    path("calculators/four/", section_page, {"key": "calculators", "page": "FOUR"}),
    path("calculators/sofa/", section_page, {"key": "calculators", "page": "SOFA"}),
    path("calculators/ibw/", section_page, {"key": "calculators", "page": "IBW"}),
    path("calculators/renal/", section_page, {"key": "calculators", "page": "Renal"}),
    path("calculators/infusion/", section_page, {"key": "calculators", "page": "Infusion"}),
    path("calculators/kdigo/", section_page, {"key": "calculators", "page": "KDIGO"}),
    path("documents/preoperative-questionnaire/", section_page, {"key": "documents", "page": "preoperative-questionnaire"}),
    path("documents/preoperative-examination/", section_page, {"key": "documents", "page": "preoperative-examination"}),
    path("documents/anesthesia-preparation/", section_page, {"key": "documents", "page": "anesthesia-preparation"}),
    path("", include(wagtail_urls)),
]
