"""Allowlist for immutable standalone scale revisions."""
SCALE_KEYS = {"RASS": "rass", "GCS": "gcs", "FOUR": "four", "ASA": "asa", "SOFA": "sofa", "KDIGO": "kdigo", "IBW": "ibw", "Renal": "renal", "Infusion": "infusion"}
VERSIONED_KEYS = frozenset(SCALE_KEYS) | {"qSOFA"}
