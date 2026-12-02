from pathlib import Path
import os
from playwright.sync_api import sync_playwright, expect
out=Path("browser-artifacts")
out.mkdir(exist_ok=True)
with sync_playwright() as p:
    browser=getattr(p,os.environ.get('PULSE_BROWSER','chromium')).launch()
    for name,viewport in [("desktop",{"width":1440,"height":900}),("mobile",{"width":390,"height":844})]:
        page=browser.new_page(viewport=viewport)
        try:
            response=page.goto("http://127.0.0.1:8000/theory/browser-ci-article/")
            assert response.status==200
            expect(page.get_by_role("heading",name="Browser test article",exact=True)).to_be_visible()
            expect(page.get_by_text("Clinical browser marker",exact=True)).to_be_visible()
            expect(page.get_by_text("Study browser marker",exact=True)).to_have_count(0)
            assert page.locator("h1").bounding_box()["y"] < page.locator(".article-meta").bounding_box()["y"] < page.locator(".article-modes").bounding_box()["y"]
            expect(page.locator(".theory-formula .katex")).to_be_visible()
            expect(page.locator(".chart-plot svg")).to_be_visible()
            expect(page.locator(".algorithm-diagram svg")).to_be_visible()
            expect(page.locator(".theory-gallery img")).to_be_visible()
            expect(page.get_by_role("link",name="Browser calculator link")).to_be_visible()
            expect(page.locator(".theory-tabs [role=tab]")).to_have_count(2)
            page.locator(".theory-tabs [role=tab]").nth(1).click()
            expect(page.locator(".theory-tabs [role=tab]").nth(1)).to_have_attribute("aria-selected","true")
            page.get_by_role("checkbox",name="Item").check()
            expect(page.get_by_role("checkbox",name="Item")).to_be_checked()
            page.get_by_text("Expand",exact=True).click()
            expect(page.locator("details").filter(has=page.get_by_text("Expand",exact=True))).to_have_attribute("open","")
            expect(page.locator(".video-player iframe, .video-player video")).to_have_count(0)
            page.get_by_role("link",name="Изучение",exact=True).click()
            expect(page.get_by_text("Study browser marker",exact=True)).to_be_visible()
            page.go_back()
            expect(page.get_by_text("Clinical browser marker",exact=True)).to_be_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), "Horizontal page overflow"

            search = page.locator("[data-global-search]")
            field = search.locator("input")
            if name == "mobile":
                search.locator("button").click()
            field.fill("Browser test article")
            result = search.locator("[data-search-items]").get_by_role("link", name="Browser test article", exact=False)
            expect(result).to_be_visible()
            search.locator("select").select_option("calculators")
            expect(search.locator("[data-search-items]")).to_contain_text("Ничего не найдено")
            search.locator("select").select_option("clinical_content")
            expect(result).to_be_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), "Search causes horizontal overflow"
            result.click()
            expect(page.get_by_role("heading", name="Browser test article", exact=True)).to_be_visible()
            page.goto("http://127.0.0.1:8000/")
            home = page.locator(".global-search-home")
            home.locator("input").fill("Browser test article")
            expect(home.get_by_role("link", name="Browser test article", exact=False)).to_be_visible()
            home.locator("select").select_option("calculators")
            expect(home.get_by_role("status")).to_have_text("Ничего не найдено")
            home.locator("input").press("Escape")
            expect(home.locator("input")).to_have_value("")
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), "Home search causes horizontal overflow"

            page.goto("http://127.0.0.1:8000/theory/browser-ci-article/")
            star = page.locator("[data-favorite-key]")
            expect(star).to_be_visible()
            expect(star).to_have_attribute("aria-pressed", "false")
            star.click()
            expect(star).to_have_attribute("aria-pressed", "true")
            page.reload()
            expect(star).to_have_attribute("aria-pressed", "true")
            page.goto("http://127.0.0.1:8000/")
            saved = page.locator(".favorites-list")
            expect(saved.get_by_role("link", name="Browser test article", exact=False)).to_be_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), "Favorites cause horizontal overflow"
            saved.get_by_role("link", name="Browser test article", exact=False).click()
            expect(star).to_have_attribute("aria-pressed", "true")
            page.goto("http://127.0.0.1:8000/")
            saved.get_by_role("button", name="Удалить из избранного: Browser test article").click()
            expect(saved).to_have_count(0)
            page.reload()
            expect(saved).to_have_count(0)
            page.goto("http://127.0.0.1:8000/theory/browser-ci-article/")
            expect(star).to_have_attribute("aria-pressed", "false")


        finally:
            page.screenshot(path=str(out/f"{name}.png"),full_page=True)
            page.close()
    browser.close()
