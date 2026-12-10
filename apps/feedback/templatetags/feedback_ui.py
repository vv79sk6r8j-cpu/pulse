from django import template
from apps.feedback.views import feedback_flags
register = template.Library()
@register.simple_tag(takes_context=True)
def feedback_options(context):
    return feedback_flags(context["request"])
