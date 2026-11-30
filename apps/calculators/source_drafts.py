from django.core.exceptions import ValidationError


def guard_source_edit(previous, proposed):
    """Unbuilt source is draft-only; never associate it with an existing bundle."""
    result = dict(proposed)
    key = "calculator_source_draft"
    if key in previous and key not in result:
        raise ValidationError("Нельзя удалить изменённый исходник обычным сохранением.")
    if key in result:
        source = result[key]
        if not isinstance(source, str) or not source.strip() or len(source.encode("utf-8")) > 100_000:
            raise ValidationError("Некорректный исходный код калькулятора.")
        result["calculator_artifact"] = None
    return result
