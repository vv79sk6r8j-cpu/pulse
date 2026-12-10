from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.utils.crypto import salted_hmac
from .models import Survey, SurveyResponse, SurveysSettings, validate_options
from django.core.exceptions import ValidationError


def respondent_key(request):
    if request.user.is_authenticated:
        return salted_hmac("survey-user", str(request.user.pk), algorithm="sha256").hexdigest()
    if not request.session.session_key:
        request.session.create()
    return salted_hmac("survey-session", request.session.session_key, algorithm="sha256").hexdigest()


def public_surveys(request):
    if not SurveysSettings.objects.filter(enabled=True).exists():
        return []
    key = respondent_key(request)
    result = []
    for survey in Survey.visible().exclude(responses__respondent_key=key):
        try:
            validate_options(survey.options)
        except ValidationError:
            continue
        result.append({"id": survey.pk, "title": survey.title, "question": survey.question,
                       "options": survey.options, "placement": survey.placement,
                       "delay": min(survey.delay_seconds, 3600), "repeatHours": survey.repeat_hours})
    return result


@require_POST
def vote(request, pk):
    if not SurveysSettings.objects.filter(enabled=True).exists():
        return JsonResponse({"error": "Опрос недоступен."}, status=404)
    survey = Survey.visible().filter(pk=pk).first()
    if not survey:
        return JsonResponse({"error": "Опрос недоступен."}, status=404)
    answer = request.POST.get("answer", "")
    try:
        validate_options(survey.options)
    except ValidationError:
        return JsonResponse({"error": "Опрос недоступен."}, status=404)
    if answer not in survey.options:
        return JsonResponse({"error": "Выберите вариант ответа."}, status=400)
    SurveyResponse.objects.get_or_create(survey=survey, respondent_key=respondent_key(request), defaults={"answer": answer})
    return JsonResponse({"ok": True})
