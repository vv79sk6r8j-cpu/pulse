import hashlib
import json
import os
from pathlib import Path

for key in ("RASS", "GCS", "FOUR", "ASA", "SOFA", "KDIGO", "IBW", "Renal", "Infusion"):
    root = Path("calculator_build") / key.lower()
    assert {p.name for p in root.iterdir()} == {"bundle.js"}
    payload = (root / "bundle.js").read_bytes()
    assert 0 < len(payload) <= 8 * 1024 * 1024
    (root / "manifest.json").write_text(json.dumps({
        "calculator": key, "sha256": hashlib.sha256(payload).hexdigest(),
        "git_commit": os.environ["GITHUB_SHA"], "ci_run": int(os.environ["GITHUB_RUN_ID"]),
    }), encoding="utf-8")
