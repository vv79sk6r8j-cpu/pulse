"""Managed baseline editorial groups; no user assignments."""
from django.contrib.auth.models import Group, Permission
from django.db import transaction

MATERIALS = {"clinical_content":"article","calculators":"calculator","pocus":"protocol","documents":"document","references":"reference"}
COMMON = {"wagtailadmin.access_admin","relations.view_revisionrecord"} | {f"{app}.view_{model}" for app,model in MATERIALS.items()}
EDITOR = COMMON | {"relations.add_revisionrecord","relations.change_revisionrecord"} | {f"{app}.add_{model}" for app,model in MATERIALS.items()}
VALIDATOR = COMMON | {"relations.change_revisionrecord","relations.validate_revisionrecord","relations.publish_revisionrecord","relations.block_revisionrecord","relations.unblock_revisionrecord"}
ADMIN = EDITOR | {"relations.block_revisionrecord","relations.unblock_revisionrecord","relations.publish_revisionrecord","relations.manage_material_visibility","relations.archive_material","relations.restore_archived_material","core.view_section","core.change_section"}
ROLES = {"Редактор":EDITOR,"Клинический валидатор":VALIDATOR,"Администратор":ADMIN}

@transaction.atomic
def sync_editorial_roles():
    permissions = {f"{p.content_type.app_label}.{p.codename}":p for p in Permission.objects.select_related("content_type")}
    missing = set.union(*ROLES.values()) - permissions.keys()
    if missing:
        raise RuntimeError("Missing permissions: "+", ".join(sorted(missing)))
    for name,codes in ROLES.items():
        group,_=Group.objects.get_or_create(name=name)
        group.permissions.set([permissions[code] for code in sorted(codes)])
