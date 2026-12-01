import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

# Isolated UI fixture: no database publication or clinical data.
html = """<input id="kes-query" data-region="78" value="test">
<p id="kes-status" role="status"></p>
<div id="kes-favorites"></div><div id="kes-history"></div>
<button id="kes-clear-history">Clear</button>
<button data-kes-copy="TEST01">TEST01</button>
<button data-kes-favorite="test:TEST01" data-code="TEST01">☆</button>"""
script = Path("apps/references/static/references/kes.js").read_text()
with sync_playwright() as p:
    browser = getattr(p, os.environ.get("PULSE_BROWSER", "chromium")).launch()
    try:
        for viewport in ({"width": 1280, "height": 900}, {"width": 390, "height": 844}):
            page = browser.new_page(viewport=viewport)
            page.add_init_script("""
                Object.defineProperty(navigator, 'clipboard', {
                    configurable: true, value: {writeText: async value => {window.copied = value;}}
                });
            """)
            page.route("http://localhost:8765/**", lambda route: route.fulfill(
                content_type="text/html; charset=utf-8",
                body=html + "<script>" + script + "</script>"))
            page.goto("http://localhost:8765/")
            page.locator("[data-kes-copy]").click()
            expect(page.locator("#kes-status")).to_contain_text("TEST01")
            assert page.evaluate("window.copied") == "TEST01"
            favorite = page.locator("[data-kes-favorite]")
            favorite.click()
            expect(favorite).to_have_attribute("aria-pressed", "true")
            expect(page.locator("#kes-favorites a")).to_have_text("TEST01")
            page.reload()
            expect(favorite).to_have_attribute("aria-pressed", "true")
            expect(page.locator("#kes-history a")).to_have_text("test")
            page.locator("#kes-clear-history").click()
            expect(page.locator("#kes-history a")).to_have_count(0)
            favorite.click()
            expect(favorite).to_have_attribute("aria-pressed", "false")
            expect(page.locator("#kes-favorites a")).to_have_count(0)
            page.close()
    finally:
        browser.close()
