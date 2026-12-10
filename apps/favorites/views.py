import json
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_protect
from . import services

@never_cache
@csrf_protect
@require_http_methods(["GET", "POST"])
def favorites(request):
    if not request.user.is_authenticated or not request.user.is_active:
        return JsonResponse({"error": "Требуется авторизация."}, status=401)
    accepted = []
    try:
        if request.method == "POST":
            if request.content_type != "application/json":
                return JsonResponse({"error": "Ожидается JSON."}, status=415)
            if len(request.body) > 262144:
                return JsonResponse({"error": "Слишком большой запрос."}, status=413)
            data = json.loads(request.body)
            if not isinstance(data, dict):
                raise ValueError()
            action = data.get("action")
            if action == "merge":
                targets = data.get("targets")
                saved = services.merge(request.user, targets)
                confirmed = {(f.kind, f.target_key) for f in saved}
                for index, target in enumerate(targets):
                    kind, key = target.get("kind"), target.get("key")
                    if kind == "kes_legacy":
                        key = services.legacy_kes_key(target.get("region"), target.get("group"), key)
                        kind = "kes"
                    if isinstance(kind, str) and isinstance(key, str) and (kind, key) in confirmed:
                        accepted.append(index)
            elif action in ("add", "remove"):
                kind, key = data.get("kind"), data.get("key")
                if not isinstance(kind, str) or not isinstance(key, str) or len(kind) > 32 or len(key) > 250:
                    raise ValueError()
                if action == "add":
                    services.add(request.user, kind, key)
                else:
                    services.remove(request.user, kind, key)
            else:
                raise ValueError()
        return JsonResponse({"results": [services.serialize(f) for f in services.visible(request.user)], "accepted": accepted})
    except (ValueError, ValidationError):
        return JsonResponse({"error": "Некорректный запрос или недоступный объект."}, status=400)
