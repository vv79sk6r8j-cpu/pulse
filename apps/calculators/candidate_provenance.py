import re
from django.core.exceptions import ValidationError
from .github_provenance import _get, REPOSITORY, BRANCH

def verify_candidate_run(run_id, commit, token):
    if type(run_id) is not int or run_id <= 0 or not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}", commit) or not token:
        raise ValidationError("Некорректные параметры проверки кандидата.")
    from django.conf import settings
    trusted = getattr(settings, "CALCULATOR_TRUSTED_BUILD_COMMITS", ())
    if commit not in trusted:
        raise ValidationError("Базовый коммит сборки не включён в доверенный список.")
    run = _get(f"/actions/runs/{run_id}", token)
    if (run.get("id") != run_id or run.get("head_sha") != commit
        or run.get("head_branch") != BRANCH
        or run.get("event") != "workflow_dispatch"
        or run.get("path") not in (".github/workflows/qsofa-source-build.yml", ".github/workflows/scale-source-build.yml")
        or run.get("status") != "completed" or run.get("conclusion") != "success"
        or run.get("run_attempt") != 1
        or (run.get("head_repository") or {}).get("full_name") != REPOSITORY
        or (run.get("repository") or {}).get("full_name") != REPOSITORY):
        raise ValidationError("Недоверенный запуск сборки кандидата.")
    jobs = _get(f"/actions/runs/{run_id}/attempts/1/jobs?per_page=100", token)
    if jobs.get("total_count") != 1 or len(jobs.get("jobs", [])) != 1:
        raise ValidationError("Неоднозначный список задач сборки.")
    job = jobs["jobs"][0]
    allowed_jobs = {"build"} if run.get("path").endswith("/qsofa-source-build.yml") else {"build (" + key + ")" for key in ("RASS","GCS","FOUR","ASA","SOFA","KDIGO","IBW","Renal","Infusion")}
    if job.get("name") not in allowed_jobs or job.get("status") != "completed" or job.get("conclusion") != "success":
        raise ValidationError("Сборка кандидата не завершена успешно.")
    artifacts = _get(f"/actions/runs/{run_id}/artifacts?per_page=100", token)
    if artifacts.get("total_count") != 1 or len(artifacts.get("artifacts", [])) != 1:
        raise ValidationError("Неоднозначный список артефактов кандидата.")
    artifact = artifacts["artifacts"][0]
    if (artifact.get("name") != ("qsofa-source-candidate" if run.get("path").endswith("/qsofa-source-build.yml") else "scale-source-candidate") or artifact.get("expired") is not False
        or type(artifact.get("id")) is not int or artifact["id"] <= 0):
        raise ValidationError("Артефакт кандидата недоступен.")
    return artifact["id"]
