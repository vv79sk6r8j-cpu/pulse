"""Shared audience rules for public communications. Fail closed on invalid rules."""
from django.core.exceptions import ValidationError

FILTER_FIELDS = frozenset(("specialty", "country", "region", "city", "workplace", "job_title", "academic_degree", "gender"))
MODES = (("all", "Все посетители"), ("authenticated", "Авторизованные"), ("filters", "По фильтрам"), ("ids", "По ID"), ("both", "Фильтры и ID"))


def validate_filters(value):
    if not isinstance(value, dict) or set(value) - FILTER_FIELDS:
        raise ValidationError("Недопустимые фильтры аудитории.")
    for values in value.values():
        if not isinstance(values, list) or not values or any(not isinstance(v, str) or not v.strip() or len(v) > 250 for v in values):
            raise ValidationError("Фильтр должен содержать непустой список значений.")


def validate_ids(value):
    if not isinstance(value, list) or any(type(v) is not int or not 0 < v <= 9223372036854775807 for v in value):
        raise ValidationError("Укажите список положительных числовых ID.")


def matches_audience(user, mode, filters=None, ids=None):
    if mode == "all":
        return True
    if not getattr(user, "is_authenticated", False) or not getattr(user, "is_active", False):
        return False
    if mode == "authenticated":
        return True
    if mode not in {"filters", "ids", "both"}:
        return False
    try:
        validate_filters(filters)
        validate_ids(ids)
    except ValidationError:
        return False
    filter_match = bool(filters) and all(getattr(user, field, None) in values for field, values in filters.items())
    id_match = user.pk in ids
    if mode == "filters":
        return filter_match
    if mode == "ids":
        return id_match
    return filter_match and id_match
