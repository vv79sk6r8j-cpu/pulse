from datetime import timedelta
from django.conf import settings
from django.core.cache import cache
from django.http import Http404
from django.shortcuts import render, redirect
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_protect
from django.db import transaction
from django.contrib.auth import get_user_model
from django import forms
from urllib.request import urlopen, Request
from urllib.parse import urlencode
import json
from .models import FeedbackSettings, FeedbackSubmission
from apps.core.sections.navigation import navigation_items


def feedback_flags(request):
    cfg = FeedbackSettings.objects.first()
    enabled = bool(cfg and cfg.enabled and (request.user.is_authenticated or cfg.allow_guests))
    return {"errors": enabled and cfg.allow_errors, "ideas": enabled and cfg.allow_ideas}

class SubmissionForm(forms.Form):
    title = forms.CharField(max_length=120, label="Заголовок")
    description = forms.CharField(max_length=4000, widget=forms.Textarea, label="Описание")
    contact = forms.CharField(max_length=200, required=False, label="Контакты")
    category = forms.ChoiceField(choices=[], required=False, label="Категория")

@csrf_protect
@require_http_methods(["GET","POST"])
def submit(request, kind):
    flags = feedback_flags(request)
    if kind not in ("error","idea") or not flags["errors" if kind=="error" else "ideas"]:
        raise Http404
    cfg = FeedbackSettings.objects.first()
    authenticated = request.user.is_authenticated
    form = SubmissionForm(request.POST if request.method=="POST" else None)
    form.fields["category"].choices = cfg.category_choices()
    if authenticated:
        form.fields.pop("contact")
    else:
        form.fields["contact"].required = cfg.require_guest_contact
    if kind=="error":
        form.fields.pop("category")
    else:
        form.fields["category"].required = True
    captcha = not authenticated and cfg.guest_captcha
    site_key = getattr(settings,"FEEDBACK_CAPTCHA_SITE_KEY","")
    secret = getattr(settings,"FEEDBACK_CAPTCHA_SERVER_KEY","")
    if request.method=="POST" and form.is_valid():
        if captcha:
            try:
                token = request.POST.get("smart-token","")
                if not token or not secret or not site_key:
                    raise ValueError()
                with urlopen(Request("https://smartcaptcha.yandexcloud.net/validate",data=urlencode({"secret":secret,"token":token}).encode()),timeout=5) as response:
                    if json.load(response).get("status")!="ok":
                        raise ValueError()
            except Exception:
                form.add_error(None,"Не удалось подтвердить проверку безопасности.")
        if not form.errors:
            data = form.cleaned_data
            user = request.user if authenticated else None
            contact = "; ".join(str(v) for v in (user.email,user.phone,user.telegram) if v) if user else data.get("contact","")
            with transaction.atomic():
                if user:
                    get_user_model().objects.select_for_update().get(pk=user.pk)
                    count = FeedbackSubmission.objects.filter(user=user,created_at__gte=timezone.now()-timedelta(hours=1)).count()
                else:
                    # Per-IP cache limit; production requires a shared cache and trusted proxy configuration.
                    key = "feedback-rate:"+request.META.get("REMOTE_ADDR","unknown")
                    cache.add(key,0,3600)
                    try:
                        count = cache.incr(key)-1
                    except ValueError:
                        form.add_error(None,"Ограничитель запросов временно недоступен.")
                        count = cfg.hourly_limit
                if count >= cfg.hourly_limit:
                    form.add_error(None,"Превышен лимит обращений. Попробуйте позже.")
                else:
                    FeedbackSubmission.objects.create(user=user,contact=contact,kind=kind,category=data.get("category",""),title=data["title"],description=data["description"],notification_pending=False)
                    request.session["feedback_sent"]=kind
                    return redirect("feedback-submit",kind=kind)
    sent = request.session.pop("feedback_sent",None)==kind if request.method=="GET" else False
    return render(request,"feedback/public.html",{"form":form,"kind":kind,"sent":sent,"captcha":captcha,"site_key":site_key,"navigation":navigation_items()})
