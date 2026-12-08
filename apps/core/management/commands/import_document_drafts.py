import base64
import hashlib
from pathlib import Path
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from apps.documents.models import Document
from apps.relations.editorial import RevisionRecord
from apps.relations.services import create_revision

TITLES = {
    "anesthesia-preparation": "Подготовка к анестезии",
    "preoperative-examination": "Предоперационный осмотр",
    "preoperative-questionnaire": "Предоперационная анкета",
}

class Command(BaseCommand):
    help = "Bind original PDF bytes to immutable revision snapshots without publication."
    def add_arguments(self, parser):
        parser.add_argument("--actor", required=True)
        parser.add_argument("--apply", action="store_true")

    @transaction.atomic
    def handle(self, *args, **options):
        actor = get_user_model().objects.get(username=options["actor"], is_active=True)
        if not actor.has_perms(("documents.add_document", "relations.add_revisionrecord")):
            raise CommandError("Missing editorial permissions")
        for slug, title in TITLES.items():
            path = Path(settings.BASE_DIR) / "src" / "documents" / (slug + ".pdf")
            payload = path.read_bytes()
            if not payload.startswith(b"%PDF-"):
                raise CommandError(f"Invalid PDF: {path.name}")
            digest = hashlib.sha256(payload).hexdigest()
            material = Document.objects.select_for_update().filter(slug=slug).first()
            if material and RevisionRecord.objects.filter(namespace="documents", material_id=material.pk).exists():
                self.stdout.write(f"SKIP {slug}: existing revisions")
                continue
            self.stdout.write(f"PLAN {slug}: {digest}")
            if not options["apply"]:
                continue
            if material is None:
                material = Document.objects.create(slug=slug, title=title, published=False)
            snapshot = {"title": material.title, "description": material.description,
                        "pdf": {"filename": path.name, "sha256": digest,
                                "data": base64.b64encode(payload).decode("ascii")}}
            revision = create_revision("documents", material.pk, "patch", actor, snapshot,
                "Перенос оригинального PDF без изменения содержимого.")
            self.stdout.write(f"CREATED {slug}: {revision.version}")
