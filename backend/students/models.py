from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from departments.models import Department
from departments.validators import (
    phone_validator,
    validate_minimum_age,
    validate_not_future,
)


class Student(models.Model):
    class Gender(models.TextChoices):
        MALE = "Male", "Male"
        FEMALE = "Female", "Female"
        OTHER = "Other", "Other"

    class Status(models.TextChoices):
        ACTIVE = "Active", "Active"
        INACTIVE = "Inactive", "Inactive"
        GRADUATED = "Graduated", "Graduated"

    roll_number = models.CharField(max_length=20, unique=True)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=10, validators=[phone_validator])
    date_of_birth = models.DateField(validators=[validate_minimum_age])
    gender = models.CharField(max_length=10, choices=Gender.choices)
    address = models.TextField()
    admission_date = models.DateField(validators=[validate_not_future])
    course_name = models.CharField(max_length=100)
    percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0")), MaxValueValidator(Decimal("100"))],
    )
    student_status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.ACTIVE
    )
    department = models.ForeignKey(
        Department, on_delete=models.PROTECT, related_name="students"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "students_student"
        ordering = ["roll_number"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(percentage__gte=0) & models.Q(percentage__lte=100),
                name="student_percentage_between_0_and_100",
            ),
            models.CheckConstraint(
                condition=models.Q(phone_number__regex=r"^[0-9]{10}$"),
                name="student_phone_10_digits",
            ),
            models.CheckConstraint(
                condition=models.Q(student_status__in=["Active", "Inactive", "Graduated"]),
                name="student_status_valid_choice",
            ),
            models.CheckConstraint(
                condition=models.Q(gender__in=["Male", "Female", "Other"]),
                name="student_gender_valid_choice",
            ),
        ]
        indexes = [
            models.Index(fields=["student_status"]),
            models.Index(fields=["last_name", "first_name"]),
        ]

    def save(self, *args, **kwargs):
        self.roll_number = (self.roll_number or "").strip()
        super().save(*args, **kwargs)

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    def __str__(self):
        return f"{self.roll_number} - {self.full_name}"
