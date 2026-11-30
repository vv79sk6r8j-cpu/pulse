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
        or run.get("path") != ".github/workflows/qsofa-source-build.yml"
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
