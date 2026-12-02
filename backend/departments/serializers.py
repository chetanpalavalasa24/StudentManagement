from rest_framework import serializers

from .models import Department
from .validators import phone_validator, validate_not_future


class DepartmentSerializer(serializers.ModelSerializer):
    student_count = serializers.SerializerMethodField()

    class Meta:
        model = Department
        fields = [
            "id", "department_name", "department_code", "description", "hod_name",
            "email", "contact_number", "established_date", "is_active",
            "student_count", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at", "student_count"]
        # Uniqueness is checked (case-insensitively) in validate_<field> below.
        extra_kwargs = {
            "department_name": {"validators": []},
            "department_code": {"validators": []},
            "email": {"validators": []},
            "contact_number": {"validators": [phone_validator]},
            "established_date": {"validators": [validate_not_future]},
        }

    def get_student_count(self, obj):
        count = getattr(obj, "student_count", None)
        return count if count is not None else obj.students.count()

    # -- helpers ----------------------------------------------------------
    def _check_unique(self, field, value, label):
        qs = Department.objects.filter(**{f"{field}__iexact": value})
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError(f"A department with this {label} already exists.")

    # -- field validation -------------------------------------------------
    def validate_department_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("This field may not be blank.")
        self._check_unique("department_name", value, "name")
        return value

    def validate_department_code(self, value):
        value = value.strip().upper()
        if not value:
            raise serializers.ValidationError("This field may not be blank.")
        self._check_unique("department_code", value, "code")
        return value

    def validate_email(self, value):
        value = value.strip().lower()
        self._check_unique("email", value, "email")
        return value

    def validate_hod_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("This field may not be blank.")
        return value
