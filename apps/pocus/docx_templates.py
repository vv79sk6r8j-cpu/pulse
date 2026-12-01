"""Validate untrusted DOCX templates before storing them in a revision."""
import base64
import hashlib
import io
import zipfile
import re
from xml.etree import ElementTree
from django.core.exceptions import ValidationError

MAX_BYTES = 2 * 1024 * 1024
MAX_EXPANDED = 20 * 1024 * 1024

def validate_upload(upload):
    if not upload.name.lower().endswith(".docx") or upload.size > MAX_BYTES:
        raise ValidationError("Загрузите DOCX размером до 2 МБ.")
    raw = upload.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValidationError("Превышен размер шаблона.")
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            entries = archive.infolist()
            names = archive.namelist()
            if len(entries) > 500 or len(set(names)) != len(names) or sum(e.file_size for e in entries) > MAX_EXPANDED:
                raise ValueError()
            if not {"[Content_Types].xml", "word/document.xml", "_rels/.rels"}.issubset(names):
                raise ValueError()
            for name in names:
                lower = name.lower()
                if any(part in lower for part in ("vbaproject", "activex", "embeddings/", "altchunk")) or ".." in name.split("/") or name.startswith("/") or "\\" in name or ":" in name:
                    raise ValueError()
                if lower.endswith((".xml", ".rels")):
                    data = archive.read(name)
                    if b"<!DOCTYPE" in data.replace(b"\x00", b"").upper() or b"<!ENTITY" in data.replace(b"\x00", b"").upper():
                        raise ValueError()
                    root = ElementTree.fromstring(data)
                    for node in root.iter():
                        if node.attrib.get("TargetMode", "").lower() == "external" or node.tag.rsplit("}", 1)[-1] in ("altChunk", "object"):
                            raise ValueError()
                    ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
                    # Permit ordinary page numbering, but not external or executable field instructions.
                    instructions = [node.get(ns + "instr", "") for node in root.iter(ns + "fldSimple")]
                    pending = []
                    for node in root.iter():
                        if node.tag == ns + "fldChar":
                            kind = node.get(ns + "fldCharType")
                            if kind == "begin":
                                pending.append([])
                            elif kind == "end" and pending:
                                instructions.append("".join(pending.pop()))
                        elif node.tag == ns + "instrText":
                            if not pending:
                                raise ValueError()
                            pending[-1].append(node.text or "")
                    if pending or any(not re.fullmatch(r"\s*(?:PAGE|NUMPAGES|SECTIONPAGES)(?:\s+\\\*\s+(?:MERGEFORMAT|Arabic|ROMAN|roman))?\s*", instruction, re.IGNORECASE) for instruction in instructions):
                        raise ValueError()
            if archive.testzip() is not None:
                raise ValueError()
    except (ValueError, RuntimeError, NotImplementedError, zipfile.BadZipFile, ElementTree.ParseError, OSError) as exc:
        raise ValidationError("Некорректный DOCX или запрещённое содержимое.") from exc
    return {"name": upload.name, "sha256": hashlib.sha256(raw).hexdigest(),
            "data": base64.b64encode(raw).decode("ascii")}


def variable_catalog(protocol):
    required = {"conclusion": "Заключение врача"}
    optional = {"patient_name": "ФИО пациента", "study_date": "Дата исследования", "doctor_name": "ФИО врача"}
    for window in protocol.get("windows", []):
        required[window["id"] + "_result"] = window["title"] + " — результат"
        optional[window["id"] + "_notes"] = window["title"] + " — дополнительные находки"
    return {"required": required, "optional": optional}


def variable_report(template, protocol):
    """Inspect paragraph text, including placeholders split across Word runs."""
    import re
    catalog = variable_catalog(protocol)
    required = set(catalog["required"])
    optional = set(catalog["optional"])
    found = set()
    malformed = False
    ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    with zipfile.ZipFile(io.BytesIO(base64.b64decode(template["data"]))) as archive:
        for name in archive.namelist():
            if not re.fullmatch(r"word/(document|header[0-9]+|footer[0-9]+)\.xml", name):
                continue
            root = ElementTree.fromstring(archive.read(name))
            for paragraph in root.iter(ns + "p"):
                value = "".join(node.text or "" for node in paragraph.iter(ns + "t"))
                found.update(re.findall(r"\{\{([a-z][a-z0-9_]*)\}\}", value))
                remainder = re.sub(r"\{\{[a-z][a-z0-9_]*\}\}", "", value)
                malformed |= "{{" in remainder or "}}" in remainder
    return {"found": sorted(found), "missing": sorted(required - found),
            "unknown": sorted(found - required - optional), "malformed": malformed,
            "required": sorted(required), "optional": sorted(optional)}
