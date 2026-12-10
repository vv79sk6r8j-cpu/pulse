import json
import re
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from django.core.exceptions import ValidationError

REPOSITORY = "vv79sk6r8j-cpu/pulse"
BRANCH = "feature/v0.5-django"
WORKFLOW = ".github/workflows/django-checks.yml"
REQUIRED_JOBS = {"django (chromium)", "django (firefox)", "django (webkit)"}


def _get(path, token):
    request = Request(
        "https://api.github.com/repos/" + REPOSITORY + path,
        headers={"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28"},
    )
    for attempt in range(3):
        try:
            with urlopen(request, timeout=15) as response:
                return json.load(response)
        except HTTPError as exc:
            if exc.code not in {429, 500, 502, 503, 504} or attempt == 2:
                raise ValidationError("Не удалось проверить запуск GitHub Actions.") from exc
        except OSError as exc:
            if attempt == 2:
                raise ValidationError("Не удалось проверить запуск GitHub Actions.") from exc
        except ValueError as exc:
            raise ValidationError("Не удалось проверить запуск GitHub Actions.") from exc
        time.sleep(2 ** attempt)


def verify_ci_run(run_id, commit, token):
    if type(run_id) is not int or run_id <= 0 or not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}", commit) or not token:
        raise ValidationError("Некорректные параметры проверки CI.")
    run = _get(f"/actions/runs/{run_id}", token)
    if (run.get("id") != run_id or run.get("head_sha") != commit
        or run.get("head_branch") != BRANCH or run.get("event") != "push"
        or run.get("path") != WORKFLOW or run.get("status") != "completed"
        or run.get("conclusion") != "success"
        or (run.get("head_repository") or {}).get("full_name") != REPOSITORY
        or (run.get("repository") or {}).get("full_name") != REPOSITORY):
        raise ValidationError("Запуск CI не соответствует доверенному источнику.")
    attempt = run.get("run_attempt")
    if type(attempt) is not int or attempt <= 0:
        raise ValidationError("Не определена попытка CI.")
    jobs = _get(f"/actions/runs/{run_id}/attempts/{attempt}/jobs?per_page=100", token)
    if jobs.get("total_count", 101) > 100:
        raise ValidationError("Неполный список задач CI.")
    successful = {job["name"] for job in jobs.get("jobs", [])
                  if job.get("status") == "completed" and job.get("conclusion") == "success"}
    if not REQUIRED_JOBS <= successful:
        raise ValidationError("Не все обязательные проверки CI пройдены.")
    artifacts = _get(f"/actions/runs/{run_id}/artifacts?per_page=100", token)
    if artifacts.get("total_count", 101) > 100:
        raise ValidationError("Неполный список артефактов CI.")
    matches = [a for a in artifacts.get("artifacts", [])
               if a.get("name") == "qsofa-bundle-" + commit and a.get("expired") is False]
    if len(matches) != 1:
        raise ValidationError("Не найден однозначный артефакт сборки.")
    artifact = matches[0]
    if type(artifact.get("id")) is not int or artifact["id"] <= 0:
        raise ValidationError("Некорректный идентификатор артефакта.")
    return artifact["id"]
