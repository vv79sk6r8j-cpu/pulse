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
                services.merge(request.user, data.get("targets"))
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
        return JsonResponse({"results": [{"kind": f.kind, "key": f.target_key} for f in services.visible(request.user)]})
    except (ValueError, ValidationError):
        return JsonResponse({"error": "Некорректный запрос или недоступный объект."}, status=400)
