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
