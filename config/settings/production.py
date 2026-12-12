from .base import *
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
WAGTAILADMIN_BASE_URL = os.environ["WAGTAILADMIN_BASE_URL"]

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

PULSE_DEV_DRAFTS = os.environ.get("DJANGO_ALLOWED_HOSTS", "").strip() == "dev.pulse-air.ru"

# Keep exception diagnostics in container logs on DEV without enabling DEBUG.
if PULSE_DEV_DRAFTS:
    LOGGING = {
        "version": 1,
        "disable_existing_loggers": False,
        "handlers": {"pulse_errors": {"class": "logging.StreamHandler", "level": "ERROR"}},
        "loggers": {"django.request": {"handlers": ["pulse_errors"], "level": "ERROR", "propagate": False}},
    }
