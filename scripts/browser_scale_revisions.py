import base64
import os
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

KEYS = ("rass", "gcs", "four", "asa", "sofa", "kdigo", "ibw", "renal", "infusion")

with sync_playwright() as p:
    browser = p.chromium.launch()
    try:
        for key in ((os.environ['PULSE_SCALE'],) if os.environ.get('PULSE_SCALE') else KEYS):
            encoded = base64.b64encode(Path(f"calculator_build/{key}/bundle.js").read_bytes()).decode("ascii")
            override = json.dumps({"shortTitle": "PULSE CI", "title": "PULSE CI revision title"})
            for width, height in ((390, 844), (1440, 900)):
                page = browser.new_page(viewport={"width": width, "height": height})
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                document = (
                    '<!doctype html><html lang="ru"><head><meta charset="utf-8">'
                    '<meta name="viewport" content="width=device-width, initial-scale=1">'
                    '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; script-src data:; style-src \'unsafe-inline\'; connect-src \'none\'; form-action \'none\'; base-uri \'none\'">'
                    '</head><body><script type="application/json" id="pulse-calculator-texts">' + override + '</script>'
                    '<div id="root" data-django="true" data-page="qSOFA"></div>'
                    '<script type="module" src="data:text/javascript;base64,' + encoded + '"></script></body></html>'
                )
                try:
                    page.set_content('<iframe sandbox="allow-scripts" style="width:100%;height:100vh;border:0"></iframe>')
                    page.locator("iframe").evaluate("(frame, doc) => frame.srcdoc = doc", document)
                    frame = page.frame_locator("iframe")
                    frame.locator("#root button").first.wait_for(timeout=10000)
                    assert len(frame.locator("#root").inner_text()) > 20
                    if key != 'kdigo':
                        assert 'PULSE CI revision title' in frame.locator('#root').inner_text()
                    assert not errors, errors
                except Exception as error:
                    raise AssertionError(f"{key} ({width}x{height}): {errors}") from error
                finally:
                    page.close()
    finally:
        browser.close()
