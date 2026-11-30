import json
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

fixture = json.loads(Path("/tmp/pulse-qsofa-preview.json").read_text())
url = "http://127.0.0.1:8000" + fixture["url"]
with sync_playwright() as p:
    browser = getattr(p, os.environ.get("PULSE_BROWSER", "chromium")).launch()
    page = browser.new_page()
    try:
        page.goto(url)
        page.locator('input[name="username"]').fill("browser-ci")
        page.locator('input[name="password"]').fill("ci-only-browser-password")
        page.locator('button[type="submit"]').first.click()
        page.wait_for_url(url)
        iframe = page.locator("iframe")
        expect(iframe).to_have_attribute("sandbox", "allow-scripts")
        frame = page.frame_locator("iframe")
        expect(frame.get_by_text("CI respiratory marker", exact=True)).to_be_visible()
        inputs = frame.locator("input")
        select = frame.locator("select")
        for rr, bp, mental, score in [(21,101,"normal",0),(22,101,"normal",1),(22,100,"normal",2),(22,100,"altered",3)]:
            inputs.nth(0).fill(str(rr))
            inputs.nth(1).fill(str(bp))
            select.select_option(mental)
            expect(frame.locator(".result strong")).to_contain_text(f"qSOFA: {score}/3")
        frame.get_by_role("button", name="Сбросить поля").click()
        expect(inputs.nth(0)).to_have_value("")
        frame.get_by_role("button", name="Рассчитать").click()
        expect(frame.locator(".result")).to_have_count(0)
        page.context.add_cookies([{"name": "pulse_isolation_probe", "value": "parent-only", "url": "http://127.0.0.1:8000"}])
        assert "pulse_isolation_probe=parent-only" in page.evaluate("document.cookie")
        child = iframe.element_handle().content_frame()
        isolation = child.evaluate("""async () => {
          let parentBlocked=false, cookieBlocked=false, fetchBlocked=false;
          try { void parent.document.body; } catch { parentBlocked=true; }
          try { cookieBlocked = document.cookie === ""; } catch { cookieBlocked=true; }
          try { await fetch('https://example.invalid/'); } catch { fetchBlocked=true; }
          return {parentBlocked, cookieBlocked, fetchBlocked};
        }""")
        assert all(isolation.values()), f"Sandbox isolation failed: {isolation}"
        bundle = Path(fixture["bundle"])
        original = bundle.read_bytes()
        try:
            bundle.write_bytes(b"corrupt")
            page.reload()
            expect(page.get_by_role("alert")).to_contain_text("Нарушена целостность")
            expect(page.locator("iframe")).to_have_count(0)
        finally:
            bundle.write_bytes(original)
    finally:
        browser.close()
