import io
import json
import zipfile
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from apps.relations.editorial import RevisionRecord
from .models import Reference, ICD10Dataset


class FRNSIImportTests(TestCase):
    def test_zip_import_through_twix(self):
        user = get_user_model().objects.create_superuser(username="frnsi-admin", email="frnsi@example.org", password="test-password")
        self.client.force_login(user)
        material = Reference.objects.create(slug="icd-10", title="МКБ-10")
        revision = RevisionRecord.objects.create(namespace="references", material_id=material.pk,
            version="1.0.0", changelog_internal="Test")
        records = [
            dict(ID=1, REC_CODE="01", MKB_CODE="I", MKB_NAME="Класс", ACTUAL=1),
            dict(ID=2, REC_CODE="0101", MKB_CODE="A00-A09", MKB_NAME="Блок", ID_PARENT="1", ACTUAL=1),
            dict(ID=3, REC_CODE="0101A00", MKB_CODE="A00", MKB_NAME="Холера", ID_PARENT="2", ACTUAL=1),
            dict(ID=4, REC_CODE="0101A000", MKB_CODE="A00.0", MKB_NAME="Холера", ID_PARENT="3", ACTUAL=1, ADDL_CODE=1),
            dict(ID=5, REC_CODE="0101A001", MKB_CODE="A00.1", MKB_NAME="Архив", ID_PARENT="3", ACTUAL=0),
        ]
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            archive.writestr("source.json", json.dumps({"records": records}))
        response = self.client.post(reverse("pulse_icd10_import"), {
            "revision": revision.pk, "source_url": "https://example.org/icd",
            "source_edition": "Synthetic", "source_format": "frnsi",
            "source": SimpleUploadedFile("source.zip", buffer.getvalue()),
        })
        self.assertEqual(response.status_code, 302)
        dataset = ICD10Dataset.objects.get(revision=revision)
        self.assertEqual(dataset.nodes.count(), 4)
        self.assertEqual(dataset.nodes.get(identity__key="4").parent.identity.key, "3")
        self.assertFalse(dataset.nodes.filter(is_codable=True).exists())
        self.assertEqual(dataset.import_report["source_additional_codes"], {"4": 1})
        self.assertEqual(self.client.get("/references/icd-10/api/nodes/").status_code, 404)
