"""Import the existing PE article into an initial, unpublished editorial revision."""
from pathlib import Path
import re
from html import escape
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from apps.clinical_content.models import Article
from apps.clinical_content.blocks import TheoryBlocks
from apps.relations.editorial import RevisionRecord
from apps.relations.services import create_revision, edit_revision


def convert(source):
    result = []
    lines = source.splitlines()
    title = lines.pop(0).removeprefix("# ").strip()
    def add(kind, value):
        result.append({"type": kind, "value": value})
    def inline(value):
        # Escape source HTML; preserve ordinary Markdown links and emphasis.
        value = escape(value)
        value = re.sub(r'\[([^\]]+)\]\((https?://[^\s)]+)\)', r'<a href="\2">\1</a>', value)
        return re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', value)
    while lines:
        line = lines.pop(0)
        if not line.strip():
            continue
        heading = re.fullmatch(r'(#{2,4}) (.+)', line)
        if heading:
            add("heading", {"level": "h"+str(len(heading[1])), "text": heading[2]})
        elif line.startswith("|"):
            rows = [line]
            while lines and lines[0].startswith("|"):
                rows.append(lines.pop(0))
            cells = [[c.strip() for c in row.strip().strip("|").split("|")] for row in rows]
            if len(cells) < 3 or not all(re.fullmatch(r':?-+:?', c) for c in cells[1]):
                raise CommandError("Unsupported Markdown table")
            add("table", {"title": "", "headers": cells[0], "rows": cells[2:]})
        elif re.match(r'^[-*] ', line):
            items = [line[2:]]
            while lines and re.match(r'^[-*] ', lines[0]):
                items.append(lines.pop(0)[2:])
            add("text", "<ul>"+"".join("<li>"+inline(x)+"</li>" for x in items)+"</ul>")
        else:
            add("text", "<p>"+inline(line)+"</p>")
    stream = TheoryBlocks(required=False)
    from wagtail.blocks import StreamBlockValidationError
    try:
        return title, stream.get_prep_value(stream.clean(stream.to_python(result)))
    except StreamBlockValidationError as exc:
        raise CommandError(f"PE block validation: {exc.as_json_data()}") from exc


class Command(BaseCommand):
    help = "Plan or create the initial PE article draft; never publish."
    def add_arguments(self, parser):
        parser.add_argument("--actor", required=True)
        parser.add_argument("--apply", action="store_true")

    @transaction.atomic
    def handle(self, *args, **options):
        actor = get_user_model().objects.get(username=options["actor"], is_active=True)
        if not actor.has_perm("relations.add_revisionrecord"):
            raise CommandError("Missing editorial permission")
        article = Article.objects.select_for_update().get(legacy_key="PE")
        history = RevisionRecord.objects.filter(namespace="clinical_content", material_id=article.pk)
        existing = history.filter(status="draft").first()
        if history.exists() and (not existing or existing.snapshot.get("study") or existing.snapshot.get("clinical")):
            self.stdout.write("SKIP PE: existing nonempty or protected revision")
            return
        title, study = convert((Path(settings.BASE_DIR)/"src/articles/tela.md").read_text(encoding="utf-8"))
        snapshot = {"title": title, "description": article.description, "clinical_enabled": False,
                    "study_enabled": True, "clinical": [], "study": study, "sources": []}
        self.stdout.write(f"PLAN PE: {len(study)} blocks, initial draft")
        if options["apply"] and existing:
            revision = edit_revision(existing.pk, actor, {**existing.snapshot, **snapshot}, existing.changelog_internal + "\nПеренос исходной статьи ТЭЛА.", existing.changelog_public)
            self.stdout.write(f"UPDATED PE: {existing.version}")
        elif options["apply"]:
            revision = create_revision("clinical_content", article.pk, "patch", actor, snapshot,
                                       "Первичный перенос статьи из src/articles/tela.md; клиническая сверка не проводилась.")
            self.stdout.write(f"CREATED PE: {revision.version} / {revision.status}")
