from django.http import JsonResponse
from django.views.decorators.http import require_POST
from apps.banners.models import Banner, BannerEvent, BannersSettings
from apps.stories.models import Story, StoryEvent, StoriesSettings

@require_POST
def record_event(request, module, pk):
    config = {"banners": (Banner, BannerEvent, BannersSettings), "stories": (Story, StoryEvent, StoriesSettings)}.get(module)
    kind = request.POST.get("kind")
    if not config or kind not in ("view", "click"):
        return JsonResponse({"ok": False}, status=400)
    model, event, settings = config
    if not settings.objects.filter(enabled=True).exists():
        return JsonResponse({"ok": False}, status=404)
    qs = model.visible().filter(pk=pk, audience_mode="all")
    if module == "banners":
        qs = qs.filter(placement="home")
    material = qs.first()
    if not material or (kind == "click" and not material.target_url):
        return JsonResponse({"ok": False}, status=404)
    key = f"communication:{module}:{pk}:{kind}"
    if not request.session.get(key):
        event.objects.create(material=material, kind=kind)
        request.session[key] = True
    return JsonResponse({"ok": True})
