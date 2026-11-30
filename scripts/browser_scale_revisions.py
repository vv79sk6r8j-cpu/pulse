import base64
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch()
    for key in ("rass", "gcs", "four", "asa", "sofa", "kdigo", "ibw", "renal", "infusion"):
        page = browser.new_page(viewport={"width": 390, "height": 844})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        encoded = base64.b64encode(Path(f"calculator_build/{key}/bundle.js").read_bytes()).decode("ascii")
        page.set_content('<div id="root"></div><script type="module" src="data:text/javascript;base64,' + encoded + '"></script>')
        try:
            page.wait_for_function("document.querySelector('#root').textContent.length > 20", timeout=10000)
            assert page.locator("button").count() >= 1
            assert not errors, errors
        except Exception as error:
            raise AssertionError(f"{key}: {errors}") from error
        page.close()
    browser.close()
