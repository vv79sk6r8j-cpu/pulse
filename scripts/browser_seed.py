from io import BytesIO
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
from wagtail.images import get_image_model
from django.contrib.auth import get_user_model
from apps.clinical_content.models import Article
from apps.relations.services import create_revision, transition_revision, publish_revision
actor=get_user_model().objects.create_superuser(username="browser-ci",password="ci-only-browser-password")
article=Article.objects.create(title="Browser test article",slug="browser-ci-article",published=False)
snapshot={"title":article.title,"description":"Browser fixture","clinical_enabled":True,"study_enabled":True,"clinical":[{"type":"heading","value":{"text":"Clinical browser marker","level":"h2"}}],"study":[{"type":"heading","value":{"text":"Study browser marker","level":"h2"}}],"sources":[]}
buffer = BytesIO()
Image.new("RGB", (20, 20)).save(buffer, "PNG")
image = get_image_model().objects.create(title="Test", file=SimpleUploadedFile("test.png", buffer.getvalue(), content_type="image/png"))
figure = dict(image=image.pk, alt="Alternative", caption="Caption", source="Test", license="Test")
source = dict(title="Source", url="https://example.org", section="", checked_on="2026-11-30")
panel = dict(title="Panel", content=[dict(type="text", value="<p>Nested</p>")])
values = {
    "heading": dict(text="Heading", level="h2"),
    "text": "<p>Text</p>", "quote": "Quote", "list": ["Item"],
    "figure": figure, "notice": dict(title="Notice", body="<p>Body</p>", style="warning"),
    "expandable": dict(title="Expand", body="<p>Body</p>"),
    "checklist": dict(title="Check", items=["Item"]),
    "source_note": source, "formula": "x=1",
    "table": dict(title="Table", headers=["A"], rows=[["B"]]),
    "steps": dict(title="Steps", steps=[dict(title="Step", body="<p>Body</p>")]),
    "clinical_algorithm": dict(title="Algorithm", nodes=[dict(key="A", body="<p>Action</p>", branches=[dict(condition="Repeat", target="A")])]),
    "gallery": [figure], "video": dict(url="https://example.org/video.mp4", caption="Video"),
    "evidence": dict(recommendation="<p>Evidence</p>", strength="A", certainty="1", source=source),
    "material_link": dict(title="Unavailable", namespace="calculators", material_id=999999, description="Hidden"),
    "chart": dict(title="Chart", kind="line", x_label="X", y_label="Y", series=[dict(name="Series", points=[dict(x=1,y=2)])], source=source, alt="Chart description"),
    "group": panel, "tabs": [panel,panel], "columns": [panel,panel], "accordion": [panel],
}

from apps.calculators.models import Calculator
calculator=Calculator.objects.filter(published=True).first()
values["material_link"]=dict(title="Browser calculator link",namespace="calculators",material_id=calculator.pk,description="Related")
snapshot["clinical"] += [dict(type=kind,value=value) for kind,value in values.items()]
revision=create_revision("clinical_content",article.pk,"patch",actor,snapshot,"Initial")
transition_revision(revision.pk,"review",actor)
transition_revision(revision.pk,"validated",actor)
publish_revision(revision.pk,actor)

from django.urls import reverse
from pathlib import Path
draft_snapshot={"title":article.title,"description":"Browser draft","clinical_enabled":True,"study_enabled":True,"clinical":[{"type":"heading","value":{"text":"Copy browser marker","level":"h2"}}],"study":[{"type":"heading","value":{"text":"Study draft marker","level":"h2"}}],"sources":[]}
draft=create_revision("clinical_content",article.pk,"patch",actor,draft_snapshot,"Browser draft")
Path("/tmp/pulse-browser-draft-url").write_text(reverse("pulse_draft_edit",args=[draft.pk]))

import json
chooser_article=Article.objects.create(title="Browser chooser article",slug="browser-chooser",published=False)
chooser_snapshot={"title":chooser_article.title,"description":"Chooser fixture","clinical_enabled":True,"study_enabled":True,"clinical":[dict(type="material_link",value=values["material_link"])],"study":[],"sources":[]}
chooser_draft=create_revision("clinical_content",chooser_article.pk,"patch",actor,chooser_snapshot,"Chooser fixture")
Path("/tmp/pulse-browser-chooser.json").write_text(json.dumps({"url":reverse("pulse_draft_edit",args=[chooser_draft.pk]),"title":article.title,"id":article.pk,"slug":article.slug,"create":reverse("pulse_material_create")}))

# Isolated permission fixtures; no production users or credentials.
from django.contrib.auth.models import Group
from apps.core.roles import sync_editorial_roles
sync_editorial_roles()
for name, group in {"editor":"Редактор","validator":"Клинический валидатор","administrator":"Администратор"}.items():
    user=get_user_model().objects.create_user(username="browser-"+name,password="ci-only-browser-password",is_staff=True)
    user.groups.add(Group.objects.get(name=group))
role_article=Article.objects.create(title="Role fixture",slug="browser-role-fixture",published=False)
role_revision=create_revision("clinical_content",role_article.pk,"patch",actor,{**draft_snapshot,"title":"Role fixture","study_enabled":False},"Role fixture")
Path("/tmp/pulse-browser-roles.json").write_text(json.dumps({key:reverse(name,args=args) for key,name,args in [
    ("card","pulse_material_card",["clinical_content",role_article.pk]),
    ("edit","pulse_draft_edit",[role_revision.pk]),
    ("review","pulse_revision_review",[role_revision.pk]),
    ("publish","pulse_revision_publish",[role_revision.pk]),
    ("preview","pulse_revision_preview",[role_revision.pk]),
    ("archive","pulse_material_archive",["clinical_content",role_article.pk]),
    ("block","pulse_material_block",["clinical_content",role_article.pk]),
]}))

# qSOFA preview fixture, using the actual standalone CI build.
import hashlib, os
from apps.calculators.models import CalculatorArtifact
from apps.calculators.editor import DEFAULT_TEXTS
qsofa = Calculator.objects.get(legacy_key="qSOFA")
payload = Path("calculator_build/qsofa/bundle.js").read_bytes()
digest = hashlib.sha256(payload).hexdigest()
commit = os.environ["GITHUB_SHA"]
target = Path(os.environ["CALCULATOR_ARTIFACT_ROOT"]) / digest / "bundle.js"
target.parent.mkdir(parents=True, exist_ok=True)
target.write_bytes(payload)
CalculatorArtifact.objects.create(calculator=qsofa, sha256=digest, git_commit=commit, ci_run=int(os.environ["GITHUB_RUN_ID"]))
qrev = create_revision("calculators", qsofa.pk, "patch", actor,
    {"title": qsofa.title, "description": "", "calculator_texts": {**DEFAULT_TEXTS, "respLabel": "CI respiratory marker"},
     "calculator_artifact": {"sha256": digest, "git_commit": commit}}, "Browser fixture")
Path("/tmp/pulse-qsofa-preview.json").write_text(json.dumps({"url": reverse("pulse_revision_preview", args=[qrev.pk]), "bundle": str(target)}))

# Published fixture is deliberately inserted directly in the disposable CI database.
from apps.relations.editorial import RevisionRecord
RevisionRecord.objects.filter(namespace="calculators", material_id=qsofa.pk,
                              status="published").update(status="archived")
RevisionRecord.objects.create(namespace="calculators", material_id=qsofa.pk,
    version="90.0.0", status="published", author=actor,
    snapshot={**qrev.snapshot, "calculator_texts": {**DEFAULT_TEXTS, "respLabel": "CI published respiratory marker"}},
    changelog_internal="Public browser fixture")
Path("/tmp/pulse-qsofa-public.json").write_text(json.dumps({
    "url": reverse("material-calculators", kwargs={"slug": qsofa.slug}),
    "bundle": str(target)}))

Path("/tmp/pulse-qsofa-edit-url").write_text(reverse("pulse_draft_edit", args=[qrev.pk]))


# Synthetic ICD-10 fixture in the disposable browser CI database only.
from apps.references.models import Reference
from apps.references.import_icd10 import import_icd10
from apps.core.sections.models import Section
Section.objects.update_or_create(key="references", defaults={"enabled": True})
icd, _ = Reference.objects.get_or_create(slug="icd-10", defaults={"title": "МКБ-10"})
icd.published = True
icd.clinical_blocked = False
icd.visibility = "normal"
icd.save()
RevisionRecord.objects.filter(namespace="references", material_id=icd.pk, status="published").update(status="archived")
icd_rev = RevisionRecord.objects.create(namespace="references", material_id=icd.pk,
    version="90.0.0", author=actor, snapshot={"title": icd.title, "description": ""},
    changelog_internal="Synthetic browser fixture")
icd_rows = [
    dict(key="ci-chapter", code="I", title="Тестовый класс", kind="chapter", is_codable=False),
    dict(key="ci-category", code="A41", title="Другой сепсис", kind="category", parent_key="ci-chapter", is_codable=False),
    dict(key="ci-leaf", code="A41.9", title="Сепсис неуточненный", kind="subcategory", parent_key="ci-category",
         is_codable=True, synonyms=["Системная инфекция"], notes="Тестовая заметка"),
]
icd_dataset = import_icd10(revision_id=icd_rev.pk, source_url="https://example.org/icd",
    source_edition="Synthetic browser fixture", source_bytes=json.dumps(icd_rows).encode())
icd_dataset.import_report["source_rights_verified"] = True
icd_dataset.save(update_fields=["import_report"])
icd_rev.status = RevisionRecord.Status.PUBLISHED
icd_rev.save(update_fields=["status"])
