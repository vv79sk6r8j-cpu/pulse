import re
from django.core.exceptions import ValidationError
from .github_provenance import _get, REPOSITORY, BRANCH

def candidate_status(run_id, token):
    if type(run_id) is not int or run_id <= 0 or not token:
        raise ValidationError("Некорректный номер сборки или отсутствует токен.")
    run = _get(f"/actions/runs/{run_id}", token)
    commit = run.get("head_sha", "")
    if (run.get("id") != run_id or run.get("head_branch") != BRANCH
        or run.get("event") != "workflow_dispatch"
        or run.get("path") not in (".github/workflows/qsofa-source-build.yml", ".github/workflows/scale-source-build.yml")
        or (run.get("head_repository") or {}).get("full_name") != REPOSITORY
        or (run.get("repository") or {}).get("full_name") != REPOSITORY
        or run.get("run_attempt") != 1
        or not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}", commit)):
        raise ValidationError("Запуск не относится к доверенному workflow кандидатов.")
    return {"run_id": run_id, "commit": commit, "status": run.get("status"),
            "conclusion": run.get("conclusion")}

def import_completed_candidate(revision_id, run_id, token):
    from .candidate_storage import stage_source_candidate
    status = candidate_status(run_id, token)
    if status["status"] != "completed" or status["conclusion"] != "success":
        raise ValidationError("Сборка ещё не завершена успешно.")
    return stage_source_candidate(revision_id, run_id, status["commit"], token)


def find_candidate_run(request_id, token, calculator="qSOFA"):
    if not isinstance(request_id, str) or not re.fullmatch(r"[0-9a-f]{32}", request_id) or not token:
        raise ValidationError("Некорректный идентификатор запроса.")
    from urllib.parse import urlencode
    query = urlencode({"branch": BRANCH, "event": "workflow_dispatch", "per_page": 100})
    workflow = "qsofa-source-build.yml" if calculator == "qSOFA" else "scale-source-build.yml"
    result = _get("/actions/workflows/" + workflow + "/runs?" + query, token)
    matches = [run for run in result.get("workflow_runs", [])
               if run.get("display_title") == calculator + " " + request_id]
    if len(matches) > 1:
        raise ValidationError("Найдено несколько запусков запроса.")
    if not matches:
        return None
    return candidate_status(matches[0].get("id"), token)
