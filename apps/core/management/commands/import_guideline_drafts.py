from pathlib import Path
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from apps.clinical_content.models import Article
from apps.relations.editorial import RevisionRecord
from apps.relations.services import create_revision
from .import_legacy_article import convert

class Command(BaseCommand):
    help = "Import repository guideline drafts without publishing or replacing revisions."
    def add_arguments(self, parser):
        parser.add_argument("--actor", required=True)
        parser.add_argument("--apply", action="store_true")

    @transaction.atomic
    def handle(self, *args, **options):
        actor = get_user_model().objects.get(username=options["actor"], is_active=True)
        if not actor.has_perm("relations.add_revisionrecord") or not actor.has_perm("clinical_content.add_article"):
            raise CommandError("Missing editorial permissions")
        root = Path(settings.BASE_DIR) / "content" / "clinical-guidelines"
        for path in sorted(root.glob("*-DRAFT.md")):
            slug = path.name.removesuffix("-DRAFT.md")
            title, study = convert(path.read_text(encoding="utf-8"))
            article = Article.objects.select_for_update().filter(slug=slug).first()
            if article and RevisionRecord.objects.filter(namespace="clinical_content", material_id=article.pk).exists():
                self.stdout.write(f"SKIP {slug}: existing revisions")
                continue
            self.stdout.write(f"PLAN {slug}: {len(study)} blocks")
            if not options["apply"]:
                continue
            if article is None:
                article = Article(slug=slug, title=title, published=False)
                article.full_clean()
                article.save()
            snapshot = {"title": title, "description": article.description,
                        "clinical_enabled": False, "study_enabled": True,
                        "clinical": [], "study": study, "sources": []}
            revision = create_revision("clinical_content", article.pk, "patch", actor, snapshot,
                f"Перенос исходного черновика {path.name}. Клиническая валидация не проводилась.")
            self.stdout.write(f"CREATED {slug}: {revision.version}")
