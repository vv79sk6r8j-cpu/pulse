import io
import json
import stat
import zipfile
from django.core.exceptions import ValidationError
from .candidate_provenance import verify_candidate_run
from .github_import import download_artifact
from .source_candidate import validate_source_candidate

def parse_candidate_archive(archive):
    if not isinstance(archive, bytes) or len(archive) > 10 * 1024 * 1024:
        raise ValidationError("Некорректный размер архива кандидата.")
    try:
        with zipfile.ZipFile(io.BytesIO(archive)) as z:
            entries = z.infolist()
            if len(entries) != 2 or {e.filename for e in entries} != {"bundle.js", "candidate.json"}:
                raise ValueError("Unexpected entries")
            for entry in entries:
                limit = 4096 if entry.filename == "candidate.json" else 8 * 1024 * 1024
                if entry.file_size > limit or entry.flag_bits & 1 or stat.S_ISLNK(entry.external_attr >> 16):
                    raise ValueError("Invalid entry")
            manifest = json.loads(z.read("candidate.json"))
            payload = z.read("bundle.js")
    except (ValueError, OSError, RuntimeError, zipfile.BadZipFile, NotImplementedError) as exc:
        raise ValidationError("Некорректный архив кандидата.") from exc
    return manifest, payload

def fetch_source_candidate(revision, run_id, commit, token):
    artifact_id = verify_candidate_run(run_id, commit, token)
    archive = download_artifact(artifact_id, token)
    manifest, payload = parse_candidate_archive(archive)
    verified = validate_source_candidate(revision, manifest, payload,
        verified_run_id=run_id, verified_base_commit=commit)
    return verified, payload
