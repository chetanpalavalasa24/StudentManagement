from django.db import models

from .validators import phone_validator, validate_not_future


class Department(models.Model):
    department_name = models.CharField(max_length=100, unique=True)
    department_code = models.CharField(max_length=10, unique=True)
    description = models.TextField(blank=True, default="")
    hod_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    contact_number = models.CharField(max_length=10, validators=[phone_validator])
    established_date = models.DateField(validators=[validate_not_future])
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "departments_department"
        ordering = ["department_name"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(contact_number__regex=r"^[0-9]{10}$"),
                name="department_contact_number_10_digits",
            ),
        ]

    def save(self, *args, **kwargs):
        self.department_name = (self.department_name or "").strip()
        self.department_code = (self.department_code or "").strip().upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.department_code} - {self.department_name}"
