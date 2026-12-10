from django.urls import reverse, path
from django.core.exceptions import PermissionDenied
from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.views.decorators.http import require_http_methods
from django.db.models import Q
from django.utils import timezone
from django.views.decorators.csrf import csrf_protect
from wagtail import hooks
from wagtail.admin.menu import Menu, SubmenuMenuItem, MenuItem
from apps.core.wagtail_hooks import PermissionMenuItem
from .models import FeedbackSubmission

def is_feedback_admin(user):
    return user.is_active and (user.is_superuser or user.groups.filter(name="Администратор").exists())

class AdminFeedbackMenuItem(MenuItem):
    def is_shown(self, request):
        return is_feedback_admin(request.user)

@csrf_protect
@require_http_methods(["GET", "POST"])
def inbox(request, pk=None):
    if not is_feedback_admin(request.user):
        raise PermissionDenied
    if pk is not None:
        item = get_object_or_404(FeedbackSubmission, pk=pk)
        if request.method == "POST":
            action = request.POST.get("action")
            if action == "processed":
                FeedbackSubmission.objects.filter(pk=pk).exclude(status="closed").update(status="closed", processed_by=request.user, processed_at=timezone.now())
            elif action == "defer":
                FeedbackSubmission.objects.filter(pk=pk).exclude(status="closed").update(status="review")
            elif action == "reopen":
                FeedbackSubmission.objects.filter(pk=pk, status="closed").update(status="new", processed_by=None, processed_at=None)
            return redirect(reverse("pulse-feedback-inbox")+"?status=pending")
        return render(request, "feedback/inbox.html", {"item":item})
    if request.method == "POST":
        raise PermissionDenied
    qs = FeedbackSubmission.objects.all()
    status = request.GET.get("status", "")
    kind = request.GET.get("kind", "")
    query = request.GET.get("q", "").strip()[:200]
    if status == "pending":
        qs = qs.exclude(status="closed")
    elif status in ("new", "review", "closed"):
        qs = qs.filter(status=status)
    if kind in ("error", "idea"):
        qs = qs.filter(kind=kind)
    if query:
        qs = qs.filter(Q(title__icontains=query)|Q(description__icontains=query))
    return render(request, "feedback/inbox.html", {"page":Paginator(qs, 30).get_page(request.GET.get("page")), "query":query,"status":status,"kind":kind})

@hooks.register("register_admin_urls")
def urls():
    return [path("pulse-feedback/inbox/", inbox, name="pulse-feedback-inbox"), path("pulse-feedback/inbox/<int:pk>/", inbox, name="pulse-feedback-detail")]

@hooks.register("register_admin_menu_item")
def module_menu():
    items = [AdminFeedbackMenuItem("Обращения", reverse("pulse-feedback-inbox"), name="feedback-inbox", icon_name="mail"), AdminFeedbackMenuItem("Настройки", reverse("wagtailsettings:edit", args=["feedback", "feedbacksettings"]), name="feedback-settings", icon_name="cog")]
    return SubmenuMenuItem("Обратная связь", Menu(items=items), name="pulse-feedback", icon_name="mail", order=208)
