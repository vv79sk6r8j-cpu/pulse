from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError, URLError
import time
from urllib.parse import urlsplit

from django.core.exceptions import ValidationError

from .github_provenance import REPOSITORY, verify_ci_run
from .artifact_import import MAX_ARCHIVE, import_verified_archive


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def download_artifact(artifact_id, token):
    if type(artifact_id) is not int or artifact_id <= 0 or not token:
        raise ValidationError("Некорректные параметры скачивания.")
    opener = build_opener(NoRedirect())
    request = Request(
        f"https://api.github.com/repos/{REPOSITORY}/actions/artifacts/{artifact_id}/zip",
        headers={"Authorization": "Bearer " + token,
                 "Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28"},
    )
    try:
        try:
            with opener.open(request, timeout=30) as response:
                payload = response.read(MAX_ARCHIVE + 1)
        except HTTPError as exc:
            with exc:
                if exc.code != 302:
                    raise ValidationError("GitHub отклонил скачивание.")
                location = exc.headers.get("Location", "")
            parsed = urlsplit(location)
            host = parsed.hostname or ""
            if (parsed.scheme != "https" or parsed.username or parsed.password
                or parsed.port not in (None, 443)
                or not (host.endswith(".blob.core.windows.net")
                        or host.endswith(".actions.githubusercontent.com"))):
                raise ValidationError("Недоверенный адрес скачивания.")
            # Never forward the GitHub token to the signed storage URL.
            # Retry a small number of transient storage failures while preserving
            # the signed host validation and downstream digest verification.
            for attempt in range(3):
                try:
                    with opener.open(Request(location), timeout=30) as response:
                        payload = response.read(MAX_ARCHIVE + 1)
                    break
                except (HTTPError, URLError, TimeoutError, ConnectionResetError) as download_exc:
                    transient = (download_exc.code in (429, 500, 502, 503, 504)
                                 if isinstance(download_exc, HTTPError)
                                 else isinstance(download_exc, (URLError, TimeoutError, ConnectionResetError)))
                    if not transient or attempt == 2:
                        raise
                    time.sleep(attempt + 1)
    except (OSError, ValueError) as exc:
        raise ValidationError("Не удалось скачать сборку.") from exc
    if not payload or len(payload) > MAX_ARCHIVE:
        raise ValidationError("Недопустимый размер архива.")
    return payload


def import_github_artifact(run_id, commit, token):
    artifact_id = verify_ci_run(run_id, commit, token)
    payload = download_artifact(artifact_id, token)
    return import_verified_archive(payload, verified_run_id=run_id, verified_commit=commit)
