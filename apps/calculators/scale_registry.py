"""Allowlist for immutable standalone scale revisions."""
SCALE_KEYS = {"RASS": "rass", "GCS": "gcs", "FOUR": "four", "ASA": "asa", "SOFA": "sofa", "KDIGO": "kdigo", "IBW": "ibw", "Renal": "renal", "Infusion": "infusion"}
VERSIONED_KEYS = frozenset(SCALE_KEYS) | {"qSOFA"}

# Primary source file for each standalone implementation.
SOURCE_PATHS = {key: f"src/scales/{slug}.tsx" for key, slug in SCALE_KEYS.items()}
SOURCE_PATHS["RASS"] = "src/scales/rass.ts"
for key in ("IBW", "Renal", "Infusion"):
    SOURCE_PATHS[key] = f"src/calculators/{SCALE_KEYS[key]}.tsx"
SOURCE_PATHS["qSOFA"] = "src/scales/qsofa.ts"
