from difflib import SequenceMatcher
from django.core.exceptions import PermissionDenied, ValidationError
from .editorial import RevisionRecord

def compare_values(before, after, path=()):
    if type(before) is type(after) and before == after:
        return []
    if isinstance(before, dict) and isinstance(after, dict):
        changes = []
        for key in sorted(before.keys() | after.keys()):
            p = path + (key,)
            if key not in before:
                changes.append({"path":p,"kind":"added","after":after[key]})
            elif key not in after:
                changes.append({"path":p,"kind":"removed","before":before[key]})
            else:
                changes.extend(compare_values(before[key],after[key],p))
        return changes
    change = {"path":path,"kind":"changed","before":before,"after":after}
    if isinstance(before,str) and isinstance(after,str):
        a,b = before.splitlines(keepends=True),after.splitlines(keepends=True)
        change["segments"] = [{"kind":tag,"before":"".join(a[i:j]),"after":"".join(b[k:l])} for tag,i,j,k,l in SequenceMatcher(None,a,b,autojunk=False).get_opcodes()]
    return [change]

def compare_revisions(left_id, right_id, actor):
    if not actor.has_perm("relations.view_revisionrecord"):
        raise PermissionDenied
    left = RevisionRecord.objects.get(pk=left_id)
    right = RevisionRecord.objects.get(pk=right_id)
    if (left.namespace,left.material_id) != (right.namespace,right.material_id):
        raise ValidationError("Можно сравнивать только редакции одного материала.")
    def metadata(r):
        return {"id":r.pk,"version":r.version,"status":r.status,"status_label":r.get_status_display()}
    def content(r):
        return {"snapshot":r.snapshot,"changelog_internal":r.changelog_internal,"changelog_public":r.changelog_public}
    return {"left":metadata(left),"right":metadata(right),"changes":compare_values(content(left),content(right))}
