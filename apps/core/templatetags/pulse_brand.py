from django import template
from django.templatetags.static import static
import logging
from apps.core.brand import BrandSettings

register = template.Library()

@register.simple_tag(takes_context=True)
def pulse_wordmark(context):
    fallback = static("pulse/brand/wordmark.svg")
    request = context.get("request")
    if request is None:
        return fallback
    image = BrandSettings.load().public_wordmark
    if image is None:
        return fallback
    try:
        rendition = image.get_rendition("max-440x102|format-png")
        return rendition.url
    except Exception:
        logging.getLogger(__name__).exception("PULSE wordmark rendition unavailable")
        return fallback
