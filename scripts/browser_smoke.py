from pathlib import Path
from playwright.sync_api import sync_playwright, expect
out=Path("browser-artifacts")
out.mkdir(exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch()
    for name,viewport in [("desktop",{"width":1440,"height":900}),("mobile",{"width":390,"height":844})]:
        page=browser.new_page(viewport=viewport)
        try:
            response=page.goto("http://127.0.0.1:8000/theory/browser-ci-article/")
            assert response.status==200
            expect(page.get_by_role("heading",name="Browser test article",exact=True)).to_be_visible()
            expect(page.get_by_text("Clinical browser marker",exact=True)).to_be_visible()
            expect(page.get_by_text("Study browser marker",exact=True)).to_have_count(0)
            assert page.locator("h1").bounding_box()["y"] < page.locator(".article-meta").bounding_box()["y"] < page.locator(".article-modes").bounding_box()["y"]
            page.get_by_role("link",name="Изучение",exact=True).click()
            expect(page.get_by_text("Study browser marker",exact=True)).to_be_visible()
            page.go_back()
            expect(page.get_by_text("Clinical browser marker",exact=True)).to_be_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), "Horizontal page overflow"
        finally:
            page.screenshot(path=str(out/f"{name}.png"),full_page=True)
            page.close()
    browser.close()
