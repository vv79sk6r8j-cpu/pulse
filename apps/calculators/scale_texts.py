"""Discover per-tool text dictionaries shared with TypeScript."""
import json
from pathlib import Path

SOURCE_ROOT = Path(__file__).resolve().parents[2] / "src"
SPECIAL_KEYS = {"qsofa": "qSOFA", "renal": "Renal", "infusion": "Infusion"}


def load_scale_texts():
    result = {}
    for directory in ("scales", "calculators"):
        for path in sorted((SOURCE_ROOT / directory).glob("*.texts.json")):
            stem = path.name.removesuffix(".texts.json")
            key = SPECIAL_KEYS.get(stem, stem.upper())
            if key in result:
                raise ValueError(f"Duplicate text dictionary: {key}")
            with path.open(encoding="utf-8") as source:
                result[key] = json.load(source)
    if not result:
        raise RuntimeError("No calculator text dictionaries found")
    return result


SCALE_TEXTS = load_scale_texts()
TEXT_CATALOG = SCALE_TEXTS
