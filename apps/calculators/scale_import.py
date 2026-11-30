import re
from django.core.exceptions import ValidationError
from .scale_registry import SCALE_KEYS
from .github_provenance import _get, REPOSITORY, BRANCH
from .github_import import download_artifact
from .artifact_import import parse_artifact_archive
from .artifact_registration import register_verified_artifact

def import_scale(key, run_id, commit, token):
    if key not in SCALE_KEYS or type(run_id) is not int or run_id <= 0 or not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}", commit) or not token:
        raise ValidationError("Некорректные параметры импорта.")
    run = _get(f"/actions/runs/{run_id}", token)
    expected = {"id": run_id, "head_sha": commit, "head_branch": BRANCH, "event": "push", "path": ".github/workflows/scale-revision-builds.yml", "status": "completed", "conclusion": "success", "run_attempt": 1}
    if any(run.get(k) != v for k, v in expected.items()) or any((run.get(k) or {}).get("full_name") != REPOSITORY for k in ("repository", "head_repository")):
        raise ValidationError("Недоверенный запуск сборки.")
    jobs = _get(f"/actions/runs/{run_id}/attempts/1/jobs?per_page=100", token)
    if jobs.get("total_count") != 1 or len(jobs.get("jobs", [])) != 1 or any(j.get("name") != "scales" or j.get("conclusion") != "success" or j.get("status") != "completed" for j in jobs["jobs"]):
        raise ValidationError("Проверки шкал не пройдены.")
    artifacts = _get(f"/actions/runs/{run_id}/artifacts?per_page=100", token)
    matches = [a for a in artifacts.get("artifacts", []) if a.get("name") == f"scale-{SCALE_KEYS[key]}-{commit}" and a.get("expired") is False]
    if artifacts.get("total_count", 101) > 100 or len(matches) != 1 or type(matches[0].get("id")) is not int or matches[0]["id"] <= 0:
        raise ValidationError("Не найден артефакт шкалы.")
    manifest, payload = parse_artifact_archive(download_artifact(matches[0]["id"], token))
    if not isinstance(manifest, dict) or manifest.get("calculator") != key:
        raise ValidationError("Артефакт другой шкалы.")
    return register_verified_artifact(manifest, payload, verified_run_id=run_id, verified_commit=commit)
