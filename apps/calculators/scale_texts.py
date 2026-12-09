"""Default metadata texts for standalone revisions, shared with TypeScript."""
import json
from pathlib import Path

with Path(__file__).with_name("text_catalog.json").open(encoding="utf-8") as catalog_file:
    TEXT_CATALOG = json.load(catalog_file)

SCALE_TEXTS = TEXT_CATALOG
