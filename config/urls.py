from django.urls import include, path
from django.contrib import admin
from wagtail.admin import urls as wagtailadmin_urls
from wagtail.documents import urls as wagtaildocs_urls
from wagtail import urls as wagtail_urls
from apps.home.views import health
from apps.core.sections.views import section_page, material_page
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
    path("calculators/<slug:slug>/", material_page, {"key":"calculators"}, name="material-calculators"),
    path("theory/<slug:slug>/", material_page, {"key":"clinical_content"}, name="material-clinical_content"),
    path("documents/<slug:slug>/", material_page, {"key":"documents"}, name="material-documents"),
    path("pocus/<slug:slug>/", material_page, {"key":"pocus"}, name="material-pocus"),
    path("references/<slug:slug>/", material_page, {"key":"references"}, name="material-references"),
    path("", include(wagtail_urls)),
]
