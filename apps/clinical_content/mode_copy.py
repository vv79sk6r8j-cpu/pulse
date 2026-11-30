from copy import deepcopy
from uuid import uuid4
from django.core.exceptions import ValidationError

def clone_blocks(value):
    result = deepcopy(value)
    def renew(node):
        if isinstance(node, dict):
            if "id" in node and "type" in node and "value" in node:
                node["id"] = str(uuid4())
            for child in node.values():
                renew(child)
        elif isinstance(node, list):
            for child in node:
                renew(child)
    renew(result)
    return result

def transfer_blocks(snapshot, source, target, *, index=None, move=False, replace=False):
    if {source,target} != {"clinical","study"}:
        raise ValidationError("Выберите два разных режима.")
    result = deepcopy(snapshot)
    origin = result.get(source, [])
    destination = result.get(target, [])
    if index is not None and (not isinstance(index,int) or not 0 <= index < len(origin)):
        raise ValidationError("Блок не найден.")
    selected = origin if index is None else [origin[index]]
    result[target] = ([] if replace else destination) + clone_blocks(selected)
    if move:
        result[source] = [] if index is None else origin[:index]+origin[index+1:]
    return result
