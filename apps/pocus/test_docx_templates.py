import base64
import hashlib
import io
import zipfile

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase

from apps.pocus.docx_templates import validate_upload
from apps.relations.admin_views import PocusDraftForm


def sample_docx(extra=None):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as archive:
        archive.writestr("[Content_Types].xml", "<Types/>")
        archive.writestr("_rels/.rels", "<Relationships/>")
        archive.writestr("word/document.xml", "<document><body/></document>")
        for name, value in (extra or {}).items():
            archive.writestr(name, value)
    return stream.getvalue()


class DocxTemplateTests(SimpleTestCase):
    def test_roundtrip(self):
        raw = sample_docx()
        result = validate_upload(SimpleUploadedFile("act.docx", raw))
        self.assertEqual(base64.b64decode(result["data"]), raw)
        self.assertEqual(result["sha256"], hashlib.sha256(raw).hexdigest())

    def test_reject_invalid(self):
        for name, raw in [
            ("act.pdf", sample_docx()),
            ("act.docx", b"invalid"),
            ("act.docx", sample_docx({"word/vbaProject.bin": b"macro"})),
            ("act.docx", sample_docx({"word/_rels/document.xml.rels": '<Relationships><Relationship TargetMode="External"/></Relationships>'})),
            ("act.docx", sample_docx({"../escape.xml": "<x/>"})),
            ("act.docx", sample_docx({"word/extra.xml": "<!DOCTYPE x><x/>"})),
            ("act.docx", b"x" * (2 * 1024 * 1024 + 1)),
        ]:
            with self.subTest(name=name), self.assertRaises(ValidationError):
                validate_upload(SimpleUploadedFile(name, raw))

    def test_existing_templates_preserved_without_upload(self):
        saved = {"filled_docx": validate_upload(SimpleUploadedFile("old.docx", sample_docx()))}
        form = PocusDraftForm(data={}, initial={"pocus_templates": saved})
        form.is_valid()
        self.assertEqual(form.cleaned_data["pocus_templates"], saved)

    def test_replace_one_template_preserves_other(self):
        saved = {key: validate_upload(SimpleUploadedFile(key + ".docx", sample_docx()))
                 for key in ("filled_docx", "blank_docx")}
        form = PocusDraftForm(data={}, files={"filled_docx": SimpleUploadedFile("new.docx", sample_docx())},
                              initial={"pocus_templates": saved})
        form.is_valid()
        result = form.cleaned_data["pocus_templates"]
        self.assertEqual(result["filled_docx"]["name"], "new.docx")
        self.assertEqual(result["blank_docx"], saved["blank_docx"])
        self.assertNotEqual(result, saved)


    def test_variable_report_split_runs_and_header(self):
        from apps.pocus.docx_templates import variable_report
        stream = io.BytesIO()
        ns = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
        with zipfile.ZipFile(stream, "w") as archive:
            archive.writestr("[Content_Types].xml", "<Types/>")
            archive.writestr("_rels/.rels", "<Relationships/>")
            archive.writestr("word/document.xml", f'<w:document xmlns:w="{ns}"><w:body><w:tbl><w:tr><w:tc><w:p><w:r><w:t>{{{{cardiac_</w:t></w:r><w:r><w:t>result}}}}</w:t></w:r></w:p></w:tc></w:tr></w:tbl></w:body></w:document>')
            archive.writestr("word/header1.xml", f'<w:hdr xmlns:w="{ns}"><w:p><w:r><w:t>{{{{conclusion}}}} {{{{unknown}}}} {{{{bad-name}}}}</w:t></w:r></w:p></w:hdr>')
        template = validate_upload(SimpleUploadedFile("act.docx", stream.getvalue()))
        protocol = {"windows": [{"id": "cardiac", "title": "Сердце"}, {"id": "lung", "title": "Лёгкое"}]}
        report = variable_report(template, protocol)
        self.assertEqual(report["missing"], ["lung_result"])
        self.assertEqual(report["unknown"], ["unknown"])
        self.assertTrue(report["malformed"])
        self.assertIn("cardiac_result", report["found"])
        self.assertIn("conclusion", report["found"])

    def test_catalog_matches_protocol(self):
        from apps.pocus.docx_templates import variable_catalog
        catalog = variable_catalog({"windows": [{"id": "lung", "title": "Лёгкое"}]})
        self.assertEqual(catalog["required"]["lung_result"], "Лёгкое — результат")
        self.assertIn("lung_notes", catalog["optional"])
        self.assertNotIn("cardiac_result", catalog["required"])


    def test_page_number_fields_are_supported(self):
        ns = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
        footer = f'<w:ftr xmlns:w="{ns}"><w:p><w:fldSimple w:instr="PAGE"/><w:fldSimple w:instr="NUMPAGES"/><w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText> SECTION</w:instrText></w:r><w:r><w:instrText>PAGES </w:instrText></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r></w:p></w:ftr>'
        raw = sample_docx({"word/footer1.xml": footer})
        self.assertEqual(base64.b64decode(validate_upload(SimpleUploadedFile("act.docx", raw))["data"]), raw)

    def test_unsupported_field_is_rejected(self):
        ns = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
        raw = sample_docx({"word/footer1.xml": f'<w:ftr xmlns:w="{ns}"><w:p><w:fldSimple w:instr="UNSUPPORTED"/></w:p></w:ftr>'})
        with self.assertRaises(ValidationError):
            validate_upload(SimpleUploadedFile("act.docx", raw))
