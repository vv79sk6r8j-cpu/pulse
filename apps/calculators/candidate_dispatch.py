import base64
import uuid
import json
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import URLError
from django.core.exceptions import ValidationError
from .source_build_request import source_build_request
from .github_provenance import REPOSITORY, BRANCH

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def dispatch_candidate(revision, token, request_id=None):
    request = source_build_request(revision)
    if not token:
        raise ValidationError("Токен запуска сборки не настроен.")
    body = json.dumps({"ref": BRANCH, "inputs": {
        "request_id": request_id or uuid.uuid4().hex,
        "source_base64": base64.b64encode(request["source"].encode("utf-8")).decode("ascii"),
        "source_sha256": request["source_sha256"], **({"calculator": request["calculator"]} if request["calculator"] != "qSOFA" else {})}}).encode("utf-8")
    workflow = "qsofa-source-build.yml" if request["calculator"] == "qSOFA" else "scale-source-build.yml"
    http = Request(
        f"https://api.github.com/repos/{REPOSITORY}/actions/workflows/{workflow}/dispatches",
        data=body, method="POST", headers={"Authorization": "Bearer " + token,
        "Accept": "application/vnd.github+json", "Content-Type": "application/json",
        "X-GitHub-Api-Version": "2022-11-28"})
    try:
        with build_opener(NoRedirect()).open(http, timeout=15) as response:
            if response.status != 204:
                raise ValidationError("GitHub не подтвердил запуск сборки.")
    except (OSError, URLError) as exc:
        raise ValidationError("GitHub не подтвердил запуск сборки. Проверьте Actions перед повтором.") from exc
    return request["source_sha256"]
