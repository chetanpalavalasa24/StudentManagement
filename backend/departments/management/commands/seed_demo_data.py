"""python manage.py seed_demo_data  -> inserts sample departments/students (idempotent)."""
from datetime import date
from decimal import Decimal

from django.core.management.base import BaseCommand

from departments.models import Department
from students.models import Student

DEPARTMENTS = [
    ("Computer Science", "CSE", "Dr. Meera Iyer", "cse@college.edu", "9876500001", date(1998, 6, 1), True),
    ("Electronics & Communication", "ECE", "Dr. Arun Nair", "ece@college.edu", "9876500002", date(1999, 6, 1), True),
    ("Mechanical Engineering", "MECH", "Dr. Sunil Rao", "mech@college.edu", "9876500003", date(1995, 6, 1), True),
    ("Civil Engineering", "CIVIL", "Dr. Latha Menon", "civil@college.edu", "9876500004", date(1994, 6, 1), False),
]
STUDENTS = [
    ("CSE2201", "Asha", "Rao", "asha.rao@student.edu", "9123400001", date(2004, 3, 12), "Female", "Active", "CSE", Decimal("88.50")),
    ("CSE2202", "Vikram", "Shah", "vikram.shah@student.edu", "9123400002", date(2003, 11, 2), "Male", "Active", "CSE", Decimal("76.25")),
    ("ECE2201", "Priya", "Nair", "priya.nair@student.edu", "9123400003", date(2004, 7, 21), "Female", "Inactive", "ECE", Decimal("69.00")),
    ("MECH2101", "Rahul", "Verma", "rahul.verma@student.edu", "9123400004", date(2002, 1, 30), "Male", "Graduated", "MECH", Decimal("81.75")),
    ("ECE2202", "Sam", "Joseph", "sam.joseph@student.edu", "9123400005", date(2004, 9, 9), "Other", "Active", "ECE", Decimal("92.10")),
]


class Command(BaseCommand):
    help = "Insert demo departments and students (safe to run more than once)."

    def handle(self, *args, **opts):
        by_code = {}
        for name, code, hod, email, phone, est, active in DEPARTMENTS:
            d, _ = Department.objects.get_or_create(
                department_code=code,
                defaults=dict(department_name=name, hod_name=hod, email=email, contact_number=phone,
                              established_date=est, is_active=active, description=f"{name} department"))
            by_code[code] = d
        for roll, fn, ln, email, phone, dob, gender, status, code, pct in STUDENTS:
            Student.objects.get_or_create(
                roll_number=roll,
                defaults=dict(first_name=fn, last_name=ln, email=email, phone_number=phone, date_of_birth=dob,
                              gender=gender, address="Bengaluru, Karnataka", admission_date=date(2022, 8, 1),
                              course_name="B.Tech", percentage=pct, student_status=status,
                              department=by_code[code]))
        self.stdout.write(self.style.SUCCESS(
            f"Demo data ready: {Department.objects.count()} departments, {Student.objects.count()} students."))
