import io
import json
import zipfile

from django.core.exceptions import ValidationError

from .artifact_registration import register_verified_artifact

MAX_ARCHIVE = 10 * 1024 * 1024
MAX_BUNDLE = 8 * 1024 * 1024
MAX_MANIFEST = 4096


def parse_artifact_archive(payload):
    if not isinstance(payload, bytes) or len(payload) > MAX_ARCHIVE:
        raise ValidationError("Недопустимый размер архива.")
    try:
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            entries = archive.infolist()
            if len(entries) != 2 or {entry.filename for entry in entries} != {"bundle.js", "manifest.json"}:
                raise ValidationError("Недопустимое содержимое архива.")
            for entry in entries:
                limit = MAX_BUNDLE if entry.filename == "bundle.js" else MAX_MANIFEST
                if entry.file_size > limit or entry.is_dir() or entry.flag_bits & 1:
                    raise ValidationError("Недопустимый файл в архиве.")
                if (entry.external_attr >> 16) & 0o170000 not in (0, 0o100000):
                    raise ValidationError("Недопустимый тип файла.")
            with archive.open("bundle.js") as stream:
                bundle = stream.read(MAX_BUNDLE + 1)
            with archive.open("manifest.json") as stream:
                raw_manifest = stream.read(MAX_MANIFEST + 1)
            if len(bundle) > MAX_BUNDLE or len(raw_manifest) > MAX_MANIFEST:
                raise ValidationError("Превышен размер файла.")
            manifest = json.loads(raw_manifest.decode("utf-8"))
            return manifest, bundle
    except (zipfile.BadZipFile, UnicodeError, ValueError, RuntimeError, OSError, NotImplementedError) as exc:
        raise ValidationError("Не удалось прочитать архив сборки.") from exc


def import_verified_archive(payload, *, verified_run_id, verified_commit):
    """Only for archives retrieved from an independently verified CI artifact."""
    manifest, bundle = parse_artifact_archive(payload)
    return register_verified_artifact(
        manifest, bundle, verified_run_id=verified_run_id, verified_commit=verified_commit)
