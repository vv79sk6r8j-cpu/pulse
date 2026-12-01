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
