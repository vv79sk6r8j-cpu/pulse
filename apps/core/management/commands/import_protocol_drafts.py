import json
from pathlib import Path
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from apps.pocus.models import Protocol
from apps.pocus.schema import validate_protocol
from apps.references.models import Reference
from apps.references.import_kes import import_kes, parse_kes
from apps.relations.editorial import RevisionRecord
from apps.relations.services import create_revision

class Command(BaseCommand):
    help = "Plan or import structured POCUS and KES drafts; never publish."
    def add_arguments(self, parser):
        parser.add_argument("--actor", required=True)
        parser.add_argument("--apply", action="store_true")
        parser.add_argument("--icd10-file", type=Path)
        parser.add_argument("--icd10-source-url")
        parser.add_argument("--icd10-source-edition")

    @transaction.atomic
    def handle(self, *args, **options):
        actor = get_user_model().objects.get(username=options["actor"], is_active=True)
        if not all(actor.has_perm(p) for p in ("relations.add_revisionrecord", "pocus.add_protocol", "references.add_reference")):
            raise CommandError("Missing editorial permissions")
        root = Path(settings.BASE_DIR) / "content"
        for path in sorted((root / "pocus").glob("*-schema-draft.json")):
            slug = path.name.removesuffix("-schema-draft.json")
            protocol = validate_protocol(json.loads(path.read_text(encoding="utf-8")))
            source = (path.parent / (slug + "-draft.md")).read_text(encoding="utf-8")
            title = source.splitlines()[0].removeprefix("# ").strip()
            self.add_draft(Protocol, slug, title, {"protocol": protocol}, actor, options["apply"])
        path = root / "references" / "kes-spb-2026-draft.json"
        payload = path.read_bytes()
        parse_kes(payload)
        revision = self.add_draft(Reference, "kes", "КЭС Санкт-Петербурга", {}, actor, options["apply"])
        if revision:
            dataset = import_kes(revision_id=revision.pk, source_bytes=payload)
            self.stdout.write(f"KES: {dataset.import_report}")
        if options["icd10_file"]:
            from apps.references.import_icd10 import import_icd10
            if not options["icd10_source_url"] or not options["icd10_source_edition"]:
                raise CommandError("ICD-10 source URL and edition are required")
            payload = options["icd10_file"].read_bytes()
            if isinstance(json.loads(payload), dict):
                from apps.references.frnsi_icd10 import normalize_frnsi
                payload = normalize_frnsi(payload)
            if not isinstance(json.loads(payload), list):
                raise CommandError("ICD-10 source must be a JSON list")
            revision = self.add_draft(Reference, "icd-10", "МКБ-10", {}, actor, options["apply"])
            if revision:
                import_icd10(revision_id=revision.pk, source_url=options["icd10_source_url"],
                    source_edition=options["icd10_source_edition"], source_bytes=payload)
        else:
            self.stdout.write("SKIP ICD-10: authoritative source file not supplied")
        for path in sorted((root / "pocus").glob("*-draft.md")):
            if not (path.parent / path.name.replace("-draft.md", "-schema-draft.json")).exists():
                source = path.read_text(encoding="utf-8")
                slug = path.name.removesuffix("-draft.md")
                title = source.splitlines()[0].removeprefix("# ").strip()
                protocol = self.convert_markdown(source)
                self.add_draft(Protocol, slug, title, {"protocol": protocol, "source_markdown": source}, actor, options["apply"])

    @staticmethod
    def convert_markdown(source):
        study = source.split("## Изучить", 1)[1].split("## Выполнить", 1)[0].strip()
        execution = source.split("## Выполнить", 1)[1].split("## Оформить", 1)[0]
        act = source.split("## Оформить", 1)[1]
        windows = []
        for line in execution.splitlines():
            if not line.startswith("|"):
                continue
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if len(cells) != 3 or cells[0] == "ID" or cells[0].startswith("---"):
                continue
            for key in cells[0].split(" / "):
                windows.append({"id": key, "title": cells[1], "side": "",
                    "probe": "", "position": "", "marker": "", "plane": "",
                    "method": "", "quality": "", "findings": cells[2],
                    "limitations": "", "media": []})
        return validate_protocol({"schema_version": 1, "windows": windows,
            "study": {"markdown": study, "blocks": [{"title": "Исходная методика", "text": study, "media": []}]},
            "act": {"markdown": act}, "sources": [],
            "import_incomplete": True})

    def add_draft(self, model, slug, title, extra, actor, apply):
        namespace = model._meta.app_label
        material = model.objects.select_for_update().filter(slug=slug).first()
        if material and RevisionRecord.objects.filter(namespace=namespace, material_id=material.pk).exists():
            self.stdout.write(f"SKIP {namespace}/{slug}: existing revisions")
            return None
        self.stdout.write(f"PLAN {namespace}/{slug}")
        if not apply:
            return None
        if material is None:
            material = model(slug=slug, title=title, published=False)
            material.full_clean()
            material.save()
        revision = create_revision(namespace, material.pk, "patch", actor,
            {"title": title, "description": material.description, **extra},
            "Перенос исходных данных из репозитория. Клиническая валидация не проводилась.")
        self.stdout.write(f"CREATED {namespace}/{slug}: {revision.version}")
        return revision
