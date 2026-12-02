"""Reusable validators (also imported by the students app)."""
from datetime import date

from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.utils import timezone

phone_validator = RegexValidator(
    regex=r"^\d{10}$",
    message="Enter exactly 10 digits (numbers only).",
    code="invalid_phone",
)

MINIMUM_STUDENT_AGE = 16


def today():
    return timezone.localdate()


def validate_not_future(value):
    if value > today():
        raise ValidationError("Date cannot be in the future.", code="future_date")


def years_before(d: date, years: int) -> date:
    try:
        return d.replace(year=d.year - years)
    except ValueError:  # 29 February
        return d.replace(year=d.year - years, day=28)


def validate_minimum_age(value):
    validate_not_future(value)
    if value > years_before(today(), MINIMUM_STUDENT_AGE):
        raise ValidationError(
            f"Student must be at least {MINIMUM_STUDENT_AGE} years old.", code="too_young"
        )
