from django.urls import include, path
from django.contrib import admin
from wagtail.admin import urls as wagtailadmin_urls
from wagtail.documents import urls as wagtaildocs_urls
from wagtail import urls as wagtail_urls
from apps.home.views import health
urlpatterns = [
    path("health/", health),
    path("django-admin/", admin.site.urls),
    path("admin/", include(wagtailadmin_urls)),
    path("media-documents/", include(wagtaildocs_urls)),
    path("", include(wagtail_urls)),
]
