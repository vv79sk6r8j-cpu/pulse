"""Normalize FRNSI ICD-10 exports without assuming clinical codability."""
import json
import re
from .icd10 import ICDEntry, validate_tree


def normalize_frnsi(source_bytes, *, approved_codable_ids):
    raw = json.loads(source_bytes.decode("utf-8-sig"))
    records = raw["records"]
    active = [row for row in records if row["ACTUAL"] == 1]
    approved = {str(value) for value in approved_codable_ids}
    result = []
    for row in sorted(active, key=lambda row: (row["REC_CODE"], row["ID"])):
        key = str(row["ID"])
        code = row["MKB_CODE"]
        parent = row.get("ID_PARENT")
        if not parent:
            kind = "chapter"
        elif "-" in code or not re.match(r"^[A-ZА-Я][0-9]{2}", code):
            kind = "block"
        elif re.fullmatch(r"[A-ZА-Я][0-9]{2}", code):
            kind = "category"
        else:
            kind = "subcategory"
        additional = row.get("ADDL_CODE")
        result.append(dict(key=key, code=code, title=row["MKB_NAME"], kind=kind,
            parent_key=str(parent) if parent else None, is_codable=key in approved,
            cross_references=[str(additional)] if additional is not None else []))
    if approved - {row["key"] for row in result}:
        raise ValueError("Approved codability list contains unknown or inactive IDs")
    validate_tree(ICDEntry(**{k: v for k, v in row.items() if k != "cross_references"}) for row in result)
    return json.dumps(result, ensure_ascii=False).encode("utf-8")
