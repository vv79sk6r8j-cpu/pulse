import os, json
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
base="http://127.0.0.1:8000"
urls=json.loads(Path("/tmp/pulse-browser-roles.json").read_text())
public=base+"/theory/browser-role-fixture/"
out=Path("browser-artifacts")
out.mkdir(exist_ok=True)
with sync_playwright() as p:
    browser=getattr(p,os.environ.get("PULSE_BROWSER","chromium")).launch()
    def login(role):
        page=browser.new_page(viewport={"width":1440,"height":900})
        page.goto(base+urls["card"])
        page.locator('input[name="username"]').fill("browser-"+role)
        page.locator('input[name="password"]').fill("ci-only-browser-password")
        page.locator('button[type="submit"]').first.click()
        page.wait_for_url(base+urls["card"])
        return page
    def denied(page,key):
        response=page.request.get(base+urls[key],max_redirects=0)
        assert response.status in (302,403), (key,response.status)
    editor=login("editor")
    try:
        expect(editor.get_by_role("link",name="Редактировать",exact=True)).to_be_visible()
        expect(editor.get_by_role("link",name="Опубликовать редакцию")).to_have_count(0)
        denied(editor,"publish")
        denied(editor,"archive")
        denied(editor,"block")
        assert editor.request.get(base+urls["preview"]).status==200
        editor.goto(base+urls["edit"])
        editor.locator('button[value="review"]').click()
        editor.wait_for_url(base+urls["card"])
        assert editor.request.get(public).status==404
        denied(editor,"edit")
        editor.goto(base+urls["review"])
        expect(editor.locator('button[value="validated"]')).to_have_count(0)
        editor.screenshot(path=str(out/"roles-editor.png"),full_page=True)
    finally:
        editor.close()
    validator=login("validator")
    try:
        validator.goto(base+urls["review"])
        expect(validator.locator('button[value="validated"]')).to_be_visible()
        expect(validator.locator('button[value="validated_publish"]')).to_be_visible()
        assert validator.request.get(base+urls["publish"],max_redirects=0).status==403
        validator.locator('button[value="validated"]').click()
        validator.goto(base+urls["card"])
        expect(validator.get_by_role("link",name="Опубликовать редакцию")).to_be_visible()
        assert validator.request.get(base+urls["publish"],max_redirects=0).status==200
        assert validator.request.get(public).status==404
        validator.screenshot(path=str(out/"roles-validator.png"),full_page=True)
    finally:
        validator.close()
    administrator=login("administrator")
    try:
        expect(administrator.get_by_role("link",name="Опубликовать редакцию",exact=True)).to_be_visible()
        denied(administrator,"edit")
        expect(administrator.get_by_role("link",name="Просмотр / валидация")).to_be_visible()
        assert administrator.request.get(base+urls["archive"],max_redirects=0).status==200
        administrator.get_by_role("link",name="Опубликовать редакцию",exact=True).click()
        administrator.get_by_role("button",name="Подтвердить публикацию").click()
        assert administrator.request.get(public).status==200
        administrator.screenshot(path=str(out/"roles-administrator.png"),full_page=True)
    finally:
        administrator.close()
        browser.close()
