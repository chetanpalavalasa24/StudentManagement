from datetime import date, timedelta

from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from departments.models import Department
from students.models import Student


def dept_payload(**kw):
    data = dict(
        department_name="Computer Science", department_code="cse", description="",
        hod_name="Dr. Rao", email="cse@college.edu", contact_number="9876543210",
        established_date="1999-06-01", is_active=True,
    )
    data.update(kw)
    return data


class DepartmentApiTests(APITestCase):
    url = "/api/departments/"

    def test_create_returns_201_trims_and_uppercases(self):
        r = self.client.post(self.url, dept_payload(department_name="  Computer Science  "), format="json")
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(r.data["department_name"], "Computer Science")
        self.assertEqual(r.data["department_code"], "CSE")
        self.assertEqual(r.data["student_count"], 0)
        self.assertTrue(r.data["is_active"])
        self.assertEqual(Department.objects.count(), 1)

    def test_defaults_description_optional_is_active_true(self):
        p = dept_payload()
        del p["description"], p["is_active"]
        r = self.client.post(self.url, p, format="json")
        self.assertEqual(r.status_code, 201)
        self.assertTrue(r.data["is_active"])

    def test_required_fields(self):
        r = self.client.post(self.url, {}, format="json")
        self.assertEqual(r.status_code, 400)
        for f in ["department_name", "department_code", "hod_name", "email", "contact_number", "established_date"]:
            self.assertIn(f, r.data["errors"])
        self.assertNotIn("description", r.data["errors"])

    def test_duplicates_case_insensitive(self):
        self.client.post(self.url, dept_payload(), format="json")
        r = self.client.post(self.url, dept_payload(department_name="COMPUTER SCIENCE",
                             department_code="Cse", email="CSE@college.edu"), format="json")
        self.assertEqual(r.status_code, 400)
        for f in ["department_name", "department_code", "email"]:
            self.assertIn(f, r.data["errors"])

    def test_invalid_email_phone_future_date_blank_whitespace(self):
        future = (timezone.localdate() + timedelta(days=1)).isoformat()
        r = self.client.post(self.url, dept_payload(email="bad", contact_number="123", established_date=future,
                             hod_name="   "), format="json")
        self.assertEqual(r.status_code, 400)
        for f in ["email", "contact_number", "established_date", "hod_name"]:
            self.assertIn(f, r.data["errors"])
        r = self.client.post(self.url, dept_payload(contact_number="12345678901"), format="json")
        self.assertIn("contact_number", r.data["errors"])

    def test_update_patch_and_unique_ignores_self(self):
        did = self.client.post(self.url, dept_payload(), format="json").data["id"]
        detail = reverse("department-detail", args=[did])
        r = self.client.put(detail, dept_payload(hod_name="Dr. New"), format="json")
        self.assertEqual(r.status_code, 200, r.data)
        r = self.client.patch(detail, {"is_active": False}, format="json")
        self.assertFalse(r.data["is_active"])
        r = self.client.patch(detail, {"email": "bad"}, format="json")
        self.assertEqual(r.status_code, 400)

    def test_search_and_active_filter(self):
        self.client.post(self.url, dept_payload(), format="json")
        self.client.post(self.url, dept_payload(department_name="Mechanical", department_code="ME",
                         email="me@college.edu", is_active=False), format="json")
        self.assertEqual(len(self.client.get(self.url, {"search": "mech"}).data), 1)
        self.assertEqual(len(self.client.get(self.url, {"search": "cse"}).data), 1)
        self.assertEqual(len(self.client.get(self.url).data), 2)
        active = self.client.get(self.url, {"is_active": "true"}).data
        self.assertEqual([d["department_code"] for d in active], ["CSE"])
        self.assertEqual(len(self.client.get(self.url, {"is_active": "false"}).data), 1)
        self.assertEqual(self.client.get(self.url, {"is_active": "maybe"}).status_code, 400)

    def test_delete_blocked_when_students_exist_then_allowed(self):
        did = self.client.post(self.url, dept_payload(), format="json").data["id"]
        dept = Department.objects.get(pk=did)
        s = Student.objects.create(
            roll_number="R1", first_name="A", last_name="B", email="a@b.com", phone_number="9999999999",
            date_of_birth=date(2003, 1, 1), gender="Male", address="x", admission_date=date(2022, 1, 1),
            course_name="X", percentage=50, department=dept)
        detail = reverse("department-detail", args=[did])
        r = self.client.delete(detail)
        self.assertEqual(r.status_code, 400)
        self.assertIn("associated student", r.data["message"])
        self.assertTrue(Department.objects.filter(pk=did).exists())
        self.assertEqual(self.client.get(detail).data["student_count"], 1)
        s.delete()
        self.assertEqual(self.client.delete(detail).status_code, 204)
        self.assertEqual(self.client.get(detail).status_code, 404)

    def test_students_of_department_endpoint(self):
        did = self.client.post(self.url, dept_payload(), format="json").data["id"]
        dept = Department.objects.get(pk=did)
        Student.objects.create(
            roll_number="R1", first_name="A", last_name="B", email="a@b.com", phone_number="9999999999",
            date_of_birth=date(2003, 1, 1), gender="Male", address="x", admission_date=date(2022, 1, 1),
            course_name="X", percentage=50, department=dept)
        r = self.client.get(f"/api/departments/{did}/students/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.data), 1)
        self.assertEqual(self.client.get("/api/departments/999/students/").status_code, 404)


class DatabaseConstraintTests(APITestCase):
    """Constraints are enforced by the database itself, not only by serializers."""

    def test_fk_is_protected_on_delete(self):
        dept = Department.objects.create(**{k: v for k, v in dept_payload().items() if k != "established_date"},
                                         established_date=date(2000, 1, 1))
        Student.objects.create(
            roll_number="R1", first_name="A", last_name="B", email="a@b.com", phone_number="9999999999",
            date_of_birth=date(2003, 1, 1), gender="Male", address="x", admission_date=date(2022, 1, 1),
            course_name="X", percentage=50, department=dept)
        with self.assertRaises(ProtectedError):
            dept.delete()

    def test_db_check_constraint_percentage(self):
        dept = Department.objects.create(**{k: v for k, v in dept_payload().items() if k != "established_date"},
                                         established_date=date(2000, 1, 1))
        with self.assertRaises(IntegrityError), transaction.atomic():
            Student.objects.create(
                roll_number="R9", first_name="A", last_name="B", email="z@b.com", phone_number="9999999999",
                date_of_birth=date(2003, 1, 1), gender="Male", address="x", admission_date=date(2022, 1, 1),
                course_name="X", percentage=150, department=dept)
