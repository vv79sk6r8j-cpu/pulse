import base64
import os
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from playwright.sync_api import sync_playwright

NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
xml = f'<w:document xmlns:w="{NS[1:-1]}"><w:body><w:p><w:r><w:t>{{{{conclu</w:t></w:r><w:r><w:t>sion}}}}</w:t></w:r></w:p></w:body></w:document>'
parts = [[name, base64.b64encode(value.encode()).decode()] for name, value in {
    "word/document.xml": xml,
    "[Content_Types].xml": '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>',
    "_rels/.rels": '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>',
}.items()]
with sync_playwright() as p:
    browser = getattr(p, os.environ.get("PULSE_BROWSER", "chromium")).launch()
    try:
        for viewport in ({"width":1280,"height":900},{"width":390,"height":844}):
            page = browser.new_page(viewport=viewport, accept_downloads=True)
            page.set_content('<button id="export">Export</button>')
            page.add_script_tag(path=str(Path("apps/pocus/static/pocus/docx-export.js").resolve()))
            page.evaluate("""parts => {
                document.querySelector('#export').onclick = () => window.pulseDocxDownload(
                    parts, {conclusion:'Тест < & >\\nВторая строка'}, 'test.docx');
            }""", parts)
            with page.expect_download() as download:
                page.locator("#export").click()
            with ZipFile(download.value.path()) as archive:
                assert archive.testzip() is None
                assert set(archive.namelist()) == {part[0] for part in parts}
                root = ET.fromstring(archive.read("word/document.xml"))
                assert "".join(t.text or "" for t in root.iter(NS+"t")) == "Тест < & >Вторая строка"
                assert len(list(root.iter(NS+"br"))) == 1
                assert archive.read("_rels/.rels") == base64.b64decode(parts[2][1])
            page.close()
    finally:
        browser.close()
