from django.urls import reverse, path
from django.core.exceptions import PermissionDenied
from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.views.decorators.http import require_http_methods
from django.db.models import Q
from wagtail import hooks
from wagtail.admin.menu import Menu, SubmenuMenuItem, MenuItem
from apps.core.wagtail_hooks import PermissionMenuItem
from .models import FeedbackSubmission

def is_feedback_admin(user):
    return user.is_active and (user.is_superuser or user.groups.filter(name="Администратор").exists())

class AdminFeedbackMenuItem(MenuItem):
    def is_shown(self, request):
        return is_feedback_admin(request.user)

@require_http_methods(["GET", "POST"])
def inbox(request, pk=None):
    if not is_feedback_admin(request.user):
        raise PermissionDenied
    if pk is not None:
        item = get_object_or_404(FeedbackSubmission, pk=pk)
        if request.method == "POST":
            status = request.POST.get("status")
            if status in ("new", "review", "closed"):
                item.status = status
                item.save(update_fields=["status"])
            return redirect("pulse-feedback-detail", pk=pk)
        return render(request, "feedback/inbox.html", {"item":item})
    if request.method == "POST":
        raise PermissionDenied
    qs = FeedbackSubmission.objects.all()
    status = request.GET.get("status", "")
    kind = request.GET.get("kind", "")
    query = request.GET.get("q", "").strip()[:200]
    if status in ("new", "review", "closed"):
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
    items = [AdminFeedbackMenuItem("Обращения", reverse("pulse-feedback-inbox"), name="feedback-inbox", icon_name="mail"), PermissionMenuItem("Настройки", reverse("wagtailsettings:edit", args=["feedback", "feedbacksettings"]), name="feedback-settings", icon_name="cog", permissions=("feedback.change_feedbacksettings",))]
    return SubmenuMenuItem("Обратная связь", Menu(items=items), name="pulse-feedback", icon_name="mail", order=208)
