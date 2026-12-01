import os
from playwright.sync_api import sync_playwright, expect

with sync_playwright() as p:
    browser = getattr(p, os.environ.get("PULSE_BROWSER", "chromium")).launch()
    try:
        for viewport in ({"width": 1280, "height": 900}, {"width": 390, "height": 844}):
            page = browser.new_page(viewport=viewport)
            page.add_init_script("""Object.defineProperty(navigator, 'clipboard', {
                configurable: true, value: {writeText: async text => {window.copyProbe = text;}}
            });""")
            response = page.goto("http://127.0.0.1:8000/references/icd-10/")
            assert response.status == 200
            results = page.locator("#icd-results")
            detail = page.locator("#icd-detail")
            chapter = results.get_by_role("button", name="I — Тестовый класс", exact=True)
            expect(chapter).to_be_visible()
            expect(results.get_by_role("button", name="Копировать код", exact=True)).to_have_count(0)
            chapter.click()
            category = results.get_by_role("button", name="A41 — Другой сепсис", exact=True)
            expect(category).to_be_visible()
            category.click()
            leaf = results.get_by_role("button", name="A41.9 — Сепсис неуточненный", exact=True)
            expect(leaf).to_be_visible()
            page.locator("#icd-back").click()
            expect(category).to_be_visible()
            for query in ("А41.9", "системная инфекция", "сепсис"):
                page.locator("#icd-query").fill(query)
                page.locator("#icd-search button").click()
                expect(leaf).to_be_visible()
            leaf.click()
            expect(detail.get_by_role("heading", name="A41.9 — Сепсис неуточненный")).to_be_visible()
            expect(detail.get_by_text("Тестовая заметка")).to_be_visible()
            detail.get_by_role("button", name="Копировать код", exact=True).click()
            page.wait_for_function("window.copyProbe === 'A41.9'")
            detail.get_by_role("button", name="Копировать код и название", exact=True).click()
            page.wait_for_function("window.copyProbe === 'A41.9 — Сепсис неуточненный'")
            detail.get_by_role("button", name="В избранное", exact=True).click()
            assert 'key=ci-leaf' in page.url
            page.reload()
            expect(detail.get_by_role('heading', name='A41.9 — Сепсис неуточненный')).to_be_visible()
            page.locator('#icd-root').click()
            expect(chapter).to_be_visible()
            page.go_back()
            expect(detail.get_by_role('heading', name='A41.9 — Сепсис неуточненный')).to_be_visible()
            page.go_forward()
            expect(chapter).to_be_visible()
            page.get_by_text("Избранное", exact=True).click()
            saved = page.locator("#icd-favorites").get_by_role("button", name="A41.9 — Сепсис неуточненный")
            expect(saved).to_be_visible()
            saved.click()
            expect(detail.get_by_role("button", name="Убрать из избранного")).to_be_visible()
            detail.get_by_role("button", name="Убрать из избранного").click()
            expect(saved).to_have_count(0)
            page.get_by_text("Недавние диагнозы", exact=True).click()
            expect(page.locator("#icd-history").get_by_role("button", name="A41.9 — Сепсис неуточненный")).to_be_visible()
            page.locator("#icd-clear-history").click()
            expect(page.locator("#icd-history")).to_have_text("Пока пусто")
            page.locator("#icd-query").fill("nonexistent-ci-code")
            page.locator("#icd-search button").click()
            expect(page.locator("#icd-status")).to_have_text("Ничего не найдено")
            page.locator("#icd-root").click()
            expect(chapter).to_be_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "ICD-10 page overflows horizontally"
            page.close()
    finally:
        browser.close()
