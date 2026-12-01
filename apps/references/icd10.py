"""Source-independent ICD-10 import validation and code normalization."""
from dataclasses import dataclass
import re
import unicodedata

_CODE_TRANSLATION = str.maketrans("АВСЕНКМОРТХУ", "ABCEHKMOPTXY")


def normalize_code(value: str) -> str:
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", value).upper()).translate(_CODE_TRANSLATION)


@dataclass(frozen=True)
class ICDEntry:
    key: str
    code: str
    title: str
    kind: str
    parent_key: str | None = None
    is_codable: bool = False


def validate_tree(entries):
    """Return leaf keys; reject invalid structure without inferring codability."""
    nodes = {}
    codes = set()
    for entry in entries:
        if not entry.key.strip() or not entry.title.strip() or not entry.code.strip():
            raise ValueError("Missing key, title or code")
        if entry.key in nodes:
            raise ValueError(f"Duplicate key: {entry.key}")
        if entry.kind not in {"chapter", "block", "category", "subcategory"}:
            raise ValueError(f"Unknown kind: {entry.kind}")
        if entry.is_codable and entry.kind in {"chapter", "block"}:
            raise ValueError(f"Grouping node cannot be coded: {entry.key}")
        if entry.kind in {"category", "subcategory"}:
            code = normalize_code(entry.code)
            if code in codes:
                raise ValueError(f"Duplicate code: {code}")
            codes.add(code)
        nodes[entry.key] = entry
    if not nodes:
        raise ValueError("Empty classification")
    parents = set()
    for entry in nodes.values():
        if entry.parent_key is None:
            if entry.kind != "chapter":
                raise ValueError(f"Unexpected root: {entry.key}")
        else:
            if entry.parent_key not in nodes:
                raise ValueError(f"Missing parent: {entry.key}")
            if entry.kind == "chapter":
                raise ValueError(f"Chapter must be a root: {entry.key}")
            parents.add(entry.parent_key)
    checked = set()
    for key in nodes:
        chain = set()
        current = key
        while current is not None and current not in checked:
            if current in chain:
                raise ValueError(f"Cycle: {current}")
            chain.add(current)
            current = nodes[current].parent_key
        checked.update(chain)
    return set(nodes) - parents
