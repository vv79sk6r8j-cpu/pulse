"""Execute the actual candidate bundle in an isolated browser document."""
import base64
import hashlib
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path("calculator_build/qsofa")
payload = (root / "bundle.js").read_bytes()
manifest = json.loads((root / "candidate.json").read_text())
assert hashlib.sha256(payload).hexdigest() == manifest["sha256"]
assert hashlib.sha256(Path("src/scales/qsofa.ts").read_bytes()).hexdigest() == manifest["source_sha256"]
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 390, "height": 844})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    encoded = base64.b64encode(payload).decode("ascii")
    # Match the production revision context, without requiring a Django database.
    defaults = Path("src/scales/qsofa-texts.ts").read_text()
    values = json.loads(defaults[defaults.index("{"):defaults.rindex("}") + 1])
    assert len(values) == 17 and "respLabel" in values
    values["respLabel"] = "CI candidate respiratory marker"
    texts = json.dumps(values)
    page.set_content('<script type="application/json" id="pulse-calculator-texts">' + texts + '</script>' + '<div id="root" data-django="true" data-page="qSOFA"></div>'
                     '<script type="module" src="data:text/javascript;base64,' + encoded + '"></script>')
    try:
        page.wait_for_function("document.querySelector('#root').textContent.length > 20", timeout=10000)
    except Exception as error:
        raise AssertionError(f"Candidate failed to render: {errors}") from error
    assert not errors, errors
    assert page.locator("button").count() >= 2
    assert page.get_by_text("CI candidate respiratory marker", exact=True).is_visible()
    browser.close()
