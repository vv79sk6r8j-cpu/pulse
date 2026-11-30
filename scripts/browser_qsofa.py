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


# Separate anonymous context: public page must not depend on TWIX authentication.
public_fixture = json.loads(Path("/tmp/pulse-qsofa-public.json").read_text())
public_url = "http://127.0.0.1:8000" + public_fixture["url"]
with sync_playwright() as p:
    browser = getattr(p, os.environ.get("PULSE_BROWSER", "chromium")).launch()
    try:
        for viewport in ({"width": 1280, "height": 900}, {"width": 390, "height": 844}):
            page = browser.new_page(viewport=viewport)
            response = page.goto(public_url)
            assert response.status == 200
            expect(page.get_by_text("Версия 90.0.0", exact=True)).to_be_visible()
            expect(page.locator("iframe")).to_have_attribute("sandbox", "allow-scripts")
            frame = page.frame_locator("iframe")
            expect(frame.get_by_text("CI published respiratory marker", exact=True)).to_be_visible()
            expect(frame.get_by_text("CI respiratory marker", exact=True)).to_have_count(0)
            inputs = frame.locator("input")
            select = frame.locator("select")
            for rr, bp, mental, score in [(21,101,"normal",0),(22,101,"normal",1),(22,100,"normal",2),(22,100,"altered",3)]:
                inputs.nth(0).fill(str(rr))
                inputs.nth(1).fill(str(bp))
                select.select_option(mental)
                expect(frame.locator(".result strong")).to_contain_text(f"qSOFA: {score}/3")
            child = page.locator("iframe").element_handle().content_frame()
            expected = frame.locator(".result strong").inner_text()
            child.evaluate("""() => {
                window.copyProbe = "";
                Object.defineProperty(navigator, "clipboard", {configurable: true, value: {
                    writeText: async text => { window.copyProbe = text; }
                }});
            }""")
            frame.get_by_role("button", name="Копировать результат").click()
            expect(frame.get_by_role("button", name="Скопировано")).to_be_visible()
            assert child.evaluate("window.copyProbe") == expected
            child.evaluate("""() => {
                window.copyProbe = "";
                navigator.clipboard.writeText = async () => { throw new Error("Denied"); };
                document.execCommand = command => {
                    if (command !== "copy") return false;
                    window.copyProbe = document.activeElement.value;
                    return true;
                };
            }""")
            frame.get_by_role("button", name="Скопировано").click()
            child.wait_for_function("window.copyProbe !== ''")
            assert child.evaluate("window.copyProbe") == expected
            child.evaluate("document.execCommand = () => false")
            frame.get_by_role("button", name="Скопировано").click()
            expect(frame.get_by_role("alert")).to_contain_text("вручную")
            expect(frame.get_by_role("button", name="Копировать результат")).to_be_visible()
            frame.get_by_role("button", name="Сбросить поля").click()
            expect(inputs.nth(0)).to_have_value("")
            expect(frame.locator(".result")).to_have_count(0)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            child = page.locator("iframe").element_handle().content_frame()
            assert child.evaluate("document.head.querySelector('style').textContent.length > 100")
            assert child.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Calculator iframe overflows horizontally"
            for field in frame.locator("input, select").all():
                expect(field).to_be_visible()
                bounds = field.bounding_box()
                assert bounds and bounds["x"] >= 0 and bounds["x"] + bounds["width"] <= viewport["width"] + 1

            bundle = Path(public_fixture["bundle"])
            original = bundle.read_bytes()
            try:
                bundle.write_bytes(b"corrupt")
                response = page.reload()
                assert response.status == 503
                expect(page.get_by_role("alert")).to_contain_text("Калькулятор временно недоступен")
                expect(page.locator("iframe")).to_have_count(0)
            finally:
                bundle.write_bytes(original)
            page.close()
    finally:
        browser.close()

# Verify the actual TWIX editor, not just the frontend build.
with sync_playwright() as p:
    browser = getattr(p, os.environ.get("PULSE_BROWSER", "chromium")).launch()
    try:
        page = browser.new_page()
        edit_url = "http://127.0.0.1:8000" + Path("/tmp/pulse-qsofa-edit-url").read_text()
        page.goto(edit_url)
        page.locator('input[name="username"]').fill("browser-ci")
        page.locator('input[name="password"]').fill("ci-only-browser-password")
        page.locator('button[type="submit"]').first.click()
        page.wait_for_url(edit_url)
        page.get_by_text("Исходный код — ознакомительный просмотр", exact=True).click()
        editor = page.locator("details").filter(has_text="Исходный код — ознакомительный просмотр").locator(".cm-editor")
        expect(editor).to_be_visible()
        expect(editor.locator(".cm-content")).to_contain_text("calculateQsofa")
        expect(editor.locator(".cm-content")).to_have_attribute("contenteditable", "false")
        expect(page.locator("textarea[data-pulse-code-editor][readonly]")).to_be_hidden()
        page.get_by_text("Редактирование исходника (новая сборка обязательна)", exact=True).click()
        editable = page.locator(".cm-content[contenteditable=true]")
        expect(editable).to_be_visible()
        source = "export const draftMarker = 42;"
        editable.fill(source)
        expect(page.locator("textarea[name=source_draft]")).to_have_value(source)
        page.get_by_role("button", name="Сохранить черновик", exact=True).click()
        page.wait_for_url(lambda url: url != edit_url)
        page.goto(edit_url)
        expect(page.locator("textarea[name=source_draft]")).to_have_value(source)
        expect(page.locator("select[name=artifact]")).to_have_value("")
        page.get_by_role("button", name="Сохранить и отправить на валидацию").click()
        expect(page.get_by_text("Изменённый исходник требует новой подтверждённой сборки.", exact=True)).to_be_visible()
        expect(page.locator("textarea[name=source_draft]")).to_have_value(source)

    finally:
        browser.close()
