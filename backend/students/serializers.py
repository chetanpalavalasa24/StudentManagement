from rest_framework import serializers

from departments.models import Department
from departments.validators import (
    phone_validator,
    validate_minimum_age,
    validate_not_future,
)

from .models import Student


class StudentSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)
    department_name = serializers.CharField(source="department.department_name", read_only=True)
    department_code = serializers.CharField(source="department.department_code", read_only=True)
    department_is_active = serializers.BooleanField(source="department.is_active", read_only=True)

    class Meta:
        model = Student
        fields = [
            "id", "roll_number", "first_name", "last_name", "full_name", "email",
            "phone_number", "date_of_birth", "gender", "address", "admission_date",
            "course_name", "percentage", "student_status", "department",
            "department_name", "department_code", "department_is_active",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
        extra_kwargs = {
            "roll_number": {"validators": []},
            "email": {"validators": []},
            "phone_number": {"validators": [phone_validator]},
            "date_of_birth": {"validators": [validate_minimum_age]},
            "admission_date": {"validators": [validate_not_future]},
        }

    def _check_unique(self, field, value, label):
        qs = Student.objects.filter(**{f"{field}__iexact": value})
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError(f"A student with this {label} already exists.")

    def validate_roll_number(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("This field may not be blank.")
        self._check_unique("roll_number", value, "roll number")
        return value

    def validate_email(self, value):
        value = value.strip().lower()
        self._check_unique("email", value, "email")
        return value

    def _not_blank(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("This field may not be blank.")
        return value

    validate_first_name = validate_last_name = validate_address = validate_course_name = _not_blank

    def validate_department(self, department):
        """
        Business rule: a student can only be assigned/transferred to an ACTIVE department.
        Documented policy for deactivated departments: existing students stay linked and keep
        their record; they may be edited without moving, but cannot be moved INTO an inactive
        department (and new students cannot be admitted to one).
        """
        unchanged = self.instance is not None and self.instance.department_id == department.pk
        if not department.is_active and not unchanged:
            raise serializers.ValidationError(
                f"Department '{department.department_name}' is inactive. "
                "Choose an active department."
            )
        return department
