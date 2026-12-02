"""Tiny query-parameter helpers shared by both viewsets (no extra dependency needed)."""
from rest_framework.exceptions import ValidationError

TRUE_VALUES = {"true", "1", "yes"}
FALSE_VALUES = {"false", "0", "no"}


def parse_bool(raw, param="is_active"):
    value = str(raw).strip().lower()
    if value in TRUE_VALUES:
        return True
    if value in FALSE_VALUES:
        return False
    raise ValidationError({param: ["Use true or false."]})


def parse_int(raw, param):
    try:
        return int(raw)
    except (TypeError, ValueError):
        raise ValidationError({param: ["Must be a whole number."]})
