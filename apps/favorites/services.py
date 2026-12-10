"""Resolve favorites against public content only; never resolve draft revisions."""
import json
from django.core.exceptions import ValidationError
from django.db import transaction
from django.http import Http404
from apps.relations.availability import material_availability
from apps.references.models import KESEntry, Reference
from apps.references.views import published_dataset, serialize_node
from .models import Favorite

MATERIAL_KINDS = {"clinical_content", "calculators", "documents", "pocus"}

def kes_key(entry):
    return json.dumps([entry.group.dataset.region.code, entry.group.key, entry.normalized_code], ensure_ascii=False, separators=(",", ":"))

def available(kind, key):
    if not isinstance(kind, str) or not isinstance(key, str) or not key or len(key) > 250:
        return False
    if kind in MATERIAL_KINDS:
        return key.isascii() and key.isdecimal() and len(key) <= 19 and 0 < int(key) <= 9223372036854775807 and str(int(key)) == key and material_availability(kind, int(key))["available"]
    if kind == "icd10":
        try:
            return published_dataset().nodes.filter(identity__key=key).exists()
        except Http404:
            return False
    if kind == "kes":
        try:
            parts = json.loads(key)
            if not isinstance(parts, list) or len(parts) != 3 or not all(isinstance(p, str) and p for p in parts):
                return False
            if json.dumps(parts, ensure_ascii=False, separators=(",", ":")) != key:
                return False
            region, group, code = parts
        except ValueError:
            return False
        material = Reference.objects.filter(slug="kes", published=True, visibility="normal", clinical_blocked=False).first()
        if not material or not material_availability("references", material.pk)["available"]:
            return False
        return KESEntry.objects.filter(group__dataset__revision__namespace="references",
            group__dataset__revision__material_id=material.pk, group__dataset__revision__status="published",
            group__dataset__region__enabled=True, group__dataset__region__code=region,
            group__dataset__import_report__source_verified=True,
            group__dataset__import_report__source_rights_verified=True,
            group__key=group, normalized_code=code).exists()
    return False

def serialize(favorite):
    data = {"kind": favorite.kind, "key": favorite.target_key}
    if favorite.kind == "icd10":
        try:
            node = published_dataset().nodes.select_related("identity").filter(identity__key=favorite.target_key).first()
            if node:
                data.update({k: v for k, v in serialize_node(node).items() if k != "kind"})
        except Http404:
            pass
    return data

def legacy_kes_key(region, group, code):
    from apps.references.icd10 import normalize_code
    if not all(isinstance(v, str) and 0 < len(v) <= 150 for v in (region, group, code)):
        return None
    key = json.dumps([region, group, normalize_code(code)], ensure_ascii=False, separators=(",", ":"))
    return key if available("kes", key) else None

def require_user(user):
    if not user.is_authenticated or not user.is_active:
        raise ValidationError("Требуется активная учётная запись.")

def add(user, kind, key):
    require_user(user)
    if not available(kind, key):
        raise ValidationError("Объект недоступен.")
    return Favorite.objects.get_or_create(user=user, kind=kind, target_key=key)[0]

def remove(user, kind, key):
    require_user(user)
    Favorite.objects.filter(user=user, kind=kind, target_key=key).delete()

def visible(user):
    require_user(user)
    return [f for f in Favorite.objects.filter(user=user) if available(f.kind, f.target_key)]

@transaction.atomic
def merge(user, targets):
    require_user(user)
    if not isinstance(targets, list) or len(targets) > 500:
        raise ValidationError("Некорректный список избранного.")
    for target in targets:
        if not isinstance(target, dict):
            raise ValidationError("Некорректная запись.")
        kind, key = target.get("kind"), target.get("key")
        if kind == "kes_legacy":
            key = legacy_kes_key(target.get("region"), target.get("group"), key)
            kind = "kes"
        if isinstance(kind, str) and available(kind, key):
            Favorite.objects.get_or_create(user=user, kind=kind, target_key=key)
    return visible(user)
