import os
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parents[2]
SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
DEBUG = False
ALLOWED_HOSTS = [x for x in os.environ.get("DJANGO_ALLOWED_HOSTS", "").split(",") if x]
INSTALLED_APPS = [
    "django.contrib.admin", "django.contrib.auth", "django.contrib.contenttypes",
    "django.contrib.sessions", "django.contrib.messages", "django.contrib.staticfiles",
    "wagtail.contrib.settings", "wagtail.contrib.forms", "wagtail.contrib.redirects", "wagtail.embeds",
    "wagtail.sites", "wagtail.users", "wagtail.snippets", "wagtail.documents",
    "wagtail.images", "wagtail.search", "wagtail.admin", "wagtail",
    "modelcluster", "taggit",
    "apps.core",
    "apps.home",
    "apps.clinical_content",
    "apps.calculators",
    "apps.pocus",
    "apps.documents",
    "apps.references",
    "apps.banners",
    "apps.stories",
    "apps.surveys",
    "apps.feedback",
    "apps.billing",
    "apps.relations",
    "apps.search",
    "apps.favorites",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "wagtail.contrib.redirects.middleware.RedirectMiddleware",
]
ROOT_URLCONF = "config.urls"
TEMPLATES = [{"BACKEND": "django.template.backends.django.DjangoTemplates", "DIRS": [BASE_DIR / "templates"], "APP_DIRS": True, "OPTIONS": {"context_processors": ["django.template.context_processors.request", "django.contrib.auth.context_processors.auth", "django.contrib.messages.context_processors.messages"]}}]
WSGI_APPLICATION = "config.wsgi.application"
DATABASES = {"default": {"ENGINE": "django.db.backends.postgresql", "NAME": os.environ["POSTGRES_DB"], "USER": os.environ["POSTGRES_USER"], "PASSWORD": os.environ["POSTGRES_PASSWORD"], "HOST": os.environ.get("POSTGRES_HOST", "localhost"), "PORT": os.environ.get("POSTGRES_PORT", "5432")}}
AUTH_USER_MODEL = "core.User"
AUTH_PASSWORD_VALIDATORS = [{"NAME": "django.contrib.auth.password_validation."+name} for name in ["UserAttributeSimilarityValidator","MinimumLengthValidator","CommonPasswordValidator","NumericPasswordValidator"]]
LANGUAGE_CODE = "ru"
TIME_ZONE = "Europe/Moscow"
USE_I18N = True
USE_TZ = True
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
WAGTAIL_SITE_NAME = "PULSE"

STATICFILES_DIRS = [("pulse/frontend", BASE_DIR / "frontend_build")] if (BASE_DIR / "frontend_build").is_dir() else []

# Expose the same personal fields in Wagtail user management.
WAGTAIL_USER_CUSTOM_FIELDS = ["patronymic", "gender", "phone", "telegram", "country", "region", "city", "workplace", "job_title", "specialty", "academic_degree"]

WAGTAIL_USER_CREATION_FORM = "apps.core.users.forms.PulseUserCreationForm"
WAGTAIL_USER_EDIT_FORM = "apps.core.users.forms.PulseUserEditForm"

# Public captcha key and private validation secret; never expose the latter.
import os
FEEDBACK_CAPTCHA_SITE_KEY = os.environ.get("FEEDBACK_CAPTCHA_SITE_KEY", "")
FEEDBACK_CAPTCHA_SERVER_KEY = os.environ.get("FEEDBACK_CAPTCHA_SERVER_KEY", "")
