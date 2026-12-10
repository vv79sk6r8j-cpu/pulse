"""Managed baseline editorial groups; no user assignments."""
from django.contrib.auth.models import Group, Permission
from django.db import transaction

MATERIALS = {"clinical_content":"article","calculators":"calculator","pocus":"protocol","documents":"document","references":"reference"}
COMMON = {"wagtailadmin.access_admin","relations.view_revisionrecord"} | {f"{app}.view_{model}" for app,model in MATERIALS.items()}
EDITOR = COMMON | {"relations.add_revisionrecord","relations.change_revisionrecord"} | {f"{app}.add_{model}" for app,model in MATERIALS.items()}
VALIDATOR = COMMON | {"relations.change_revisionrecord","relations.validate_revisionrecord","relations.publish_revisionrecord","relations.block_revisionrecord","relations.unblock_revisionrecord"}
ADMIN = EDITOR | {"relations.block_revisionrecord","relations.unblock_revisionrecord","relations.publish_revisionrecord","relations.manage_material_visibility","relations.archive_material","relations.restore_archived_material","core.view_section","core.change_section","feedback.change_feedbacksettings","feedback.view_feedbacksettings"}
LINK_PERMISSIONS = {f"relations.{action}_materiallink" for action in ("view","add","change","delete")}
VALIDATOR |= LINK_PERMISSIONS
ADMIN |= LINK_PERMISSIONS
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

    # Default Wagtail page roles are not PULSE editorial roles.
    # Never revoke memberships or custom permissions automatically.
    from django.contrib.auth import get_user_model
    from django.apps import apps
    import logging
    logger = logging.getLogger(__name__)
    for group in Group.objects.select_for_update().filter(name__in=("Editors", "Moderators")):
        if get_user_model().objects.filter(groups=group).exists():
            logger.warning("Retaining legacy group %s: assigned users", group.name)
            continue
        if group.permissions.exclude(content_type__app_label__in=("wagtailadmin", "wagtailcore", "wagtaildocs", "wagtailimages")).exists():
            logger.warning("Retaining legacy group %s: non-Wagtail permissions", group.name)
            continue
        # Page/collection permissions are deleted with unused stock groups.
        group.delete()
