"""Convert FRNSI ICD-10 JSON exports into the PULSE draft import format."""
import json
import re
from .icd10 import ICDEntry, validate_tree

def normalize_frnsi(payload):
    records = json.loads(payload.decode("utf-8-sig"))["records"]
    active = [r for r in records if r["ACTUAL"] == 1]
    parents = {str(r["ID_PARENT"]) for r in active if r.get("ID_PARENT")}
    rows = []
    for r in sorted(active, key=lambda r: r["REC_CODE"]):
        key = str(r["ID"])
        parent = str(r["ID_PARENT"]) if r.get("ID_PARENT") else None
        code = r["MKB_CODE"]
        kind = ("chapter" if parent is None else
                "block" if "-" in code else
                "category" if re.fullmatch(r"[A-Z][0-9]{2}", code) else "subcategory")
        row = dict(key=key, parent_key=parent, code=code, title=r["MKB_NAME"],
                   kind=kind, is_codable=kind in ("category", "subcategory") and key not in parents)
        if r.get("ADDL_CODE") is not None:
            row["source_additional_code"] = r["ADDL_CODE"]
        rows.append(row)
    validate_tree([ICDEntry(**{k: row[k] for k in ("key", "parent_key", "code", "title", "kind", "is_codable")}) for row in rows])
    return json.dumps(rows, ensure_ascii=False).encode("utf-8")
