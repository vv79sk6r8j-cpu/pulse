import base64
import hashlib
import re
from django.core.exceptions import ValidationError

def verified_pdf(snapshot):
    try:
        pdf = snapshot["pdf"]
        filename = pdf["filename"]
        if not re.fullmatch(r"[a-zA-Z0-9_-]+\.pdf", filename):
            raise ValueError("filename")
        data = base64.b64decode(pdf["data"], validate=True)
        if not data.startswith(b"%PDF-") or hashlib.sha256(data).hexdigest() != pdf["sha256"]:
            raise ValueError("integrity")
        return filename, data
    except (KeyError, TypeError, ValueError) as exc:
        raise ValidationError("PDF редакции отсутствует или повреждён.") from exc


def snapshot_from_upload(upload):
    if upload.size > 10 * 1024 * 1024:
        raise ValidationError("Размер PDF не должен превышать 10 МБ.")
    data = upload.read(10 * 1024 * 1024 + 1)
    if len(data) > 10 * 1024 * 1024 or not data.startswith(b"%PDF-") or b"%%EOF" not in data[-2048:]:
        raise ValidationError("Загрузите корректный PDF-файл.")
    filename = re.sub(r"[^a-zA-Z0-9_-]", "_", upload.name.rsplit(".", 1)[0])[:100].strip("_") or "document"
    pdf = {"filename": filename + ".pdf", "data": base64.b64encode(data).decode("ascii"), "sha256": hashlib.sha256(data).hexdigest()}
    verified_pdf({"pdf": pdf})
    return pdf
