from datetime import date, timedelta
from decimal import Decimal

from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from departments.models import Department
from students.models import Student


def make_department(**kw):
    n = Department.objects.count() + 1
    data = dict(
        department_name=f"Dept {n}", department_code=f"D{n:03d}", hod_name="Dr. Head",
        email=f"dept{n}@college.edu", contact_number="9876543210",
        established_date=date(2000, 1, 1), is_active=True,
    )
    data.update(kw)
    return Department.objects.create(**data)


def student_payload(department, **kw):
    data = dict(
        roll_number="R001", first_name="Asha", last_name="Rao", email="asha@college.edu",
        phone_number="9123456780", date_of_birth="2003-05-10", gender="Female",
        address="12 MG Road, Bengaluru", admission_date="2022-08-01", course_name="B.Tech CSE",
        percentage="88.50", student_status="Active", department=department.pk,
    )
    data.update(kw)
    return data


class StudentApiTests(APITestCase):
    def setUp(self):
        self.dept = make_department()
        self.url = reverse("student-list")

    def create(self, **kw):
        return self.client.post(self.url, student_payload(self.dept, **kw), format="json")

    # --- create / persist -------------------------------------------------
    def test_create_valid_student_returns_201_and_persists(self):
        r = self.create()
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(Student.objects.count(), 1)
        self.assertEqual(r.data["department_name"], self.dept.department_name)
        self.assertEqual(Decimal(r.data["percentage"]), Decimal("88.50"))

    def test_required_fields_reported_per_field(self):
        r = self.client.post(self.url, {}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.data["status"], "error")
        for f in ["roll_number", "first_name", "last_name", "email", "phone_number", "date_of_birth",
                  "gender", "address", "admission_date", "course_name", "percentage", "department"]:
            self.assertIn(f, r.data["errors"], f)

    def test_duplicate_roll_and_email_rejected(self):
        self.assertEqual(self.create().status_code, 201)
        r = self.create(roll_number="r001", email="ASHA@college.edu")
        self.assertEqual(r.status_code, 400)
        self.assertIn("roll_number", r.data["errors"])
        self.assertIn("email", r.data["errors"])

    def test_invalid_email_phone(self):
        r = self.create(email="not-an-email", phone_number="12345")
        self.assertEqual(r.status_code, 400)
        self.assertIn("email", r.data["errors"])
        self.assertIn("phone_number", r.data["errors"])
        r = self.create(phone_number="98765abcde")
        self.assertIn("phone_number", r.data["errors"])

    def test_future_dates_rejected(self):
        future = (timezone.localdate() + timedelta(days=2)).isoformat()
        r = self.create(date_of_birth=future, admission_date=future)
        self.assertIn("date_of_birth", r.data["errors"])
        self.assertIn("admission_date", r.data["errors"])

    def test_age_under_16_rejected_and_exactly_16_allowed(self):
        today = timezone.localdate()
        young = (today - timedelta(days=15 * 365)).isoformat()
        self.assertIn("date_of_birth", self.create(date_of_birth=young).data["errors"])
        sixteen = today.replace(year=today.year - 16) if not (today.month == 2 and today.day == 29) \
            else today.replace(year=today.year - 16, day=28)
        self.assertEqual(self.create(date_of_birth=sixteen.isoformat()).status_code, 201)

    def test_percentage_range(self):
        for bad in ["-0.01", "100.01", "abc", "250"]:
            r = self.create(percentage=bad)
            self.assertEqual(r.status_code, 400, bad)
            self.assertIn("percentage", r.data["errors"])
        self.assertEqual(self.create(percentage="0").status_code, 201)
        self.assertEqual(self.create(roll_number="R002", email="b@x.com", percentage="100").status_code, 201)

    def test_invalid_choices(self):
        r = self.create(gender="Unknown", student_status="Retired")
        self.assertIn("gender", r.data["errors"])
        self.assertIn("student_status", r.data["errors"])

    # --- department eligibility ------------------------------------------
    def test_inactive_department_rejected_on_create(self):
        inactive = make_department(is_active=False)
        r = self.client.post(self.url, student_payload(inactive), format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("department", r.data["errors"])

    def test_nonexistent_department_rejected(self):
        payload = student_payload(self.dept)
        payload["department"] = 9999
        r = self.client.post(self.url, payload, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("department", r.data["errors"])

    def test_transfer_to_active_ok_and_inactive_rejected(self):
        sid = self.create().data["id"]
        other = make_department()
        inactive = make_department(is_active=False)
        url = reverse("student-detail", args=[sid])
        r = self.client.patch(url, {"department": other.pk}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Student.objects.get(pk=sid).department_id, other.pk)
        r = self.client.patch(url, {"department": inactive.pk}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(Student.objects.get(pk=sid).department_id, other.pk)

    def test_student_in_later_deactivated_department_can_still_be_edited(self):
        sid = self.create().data["id"]
        self.dept.is_active = False
        self.dept.save()
        r = self.client.patch(reverse("student-detail", args=[sid]), {"course_name": "MBA"}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertFalse(r.data["department_is_active"])

    # --- retrieve / update / delete ---------------------------------------
    def test_retrieve_put_patch_delete_and_404(self):
        sid = self.create().data["id"]
        url = reverse("student-detail", args=[sid])
        self.assertEqual(self.client.get(url).status_code, 200)
        put = student_payload(self.dept, first_name="Changed")
        r = self.client.put(url, put, format="json")
        self.assertEqual(r.status_code, 200, r.data)
        self.assertEqual(r.data["first_name"], "Changed")
        r = self.client.patch(url, {"percentage": "70"}, format="json")
        self.assertEqual(Decimal(r.data["percentage"]), Decimal("70"))
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.get(url).data["status"], "error")

    def test_partial_update_does_not_require_other_fields_and_validates_given(self):
        sid = self.create().data["id"]
        r = self.client.patch(reverse("student-detail", args=[sid]), {"phone_number": "1"}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("phone_number", r.data["errors"])

    def test_unique_check_ignores_self_on_update(self):
        sid = self.create().data["id"]
        r = self.client.patch(reverse("student-detail", args=[sid]), {"roll_number": "R001"}, format="json")
        self.assertEqual(r.status_code, 200)

    def test_unsupported_method_405(self):
        self.assertEqual(self.client.put(self.url, {}, format="json").status_code, 405)
        sid = self.create().data["id"]
        self.assertEqual(self.client.post(reverse("student-detail", args=[sid]), {}, format="json").status_code, 405)

    # --- search / filter -------------------------------------------------
    def test_search_and_filters(self):
        other = make_department()
        self.create()
        self.client.post(self.url, student_payload(other, roll_number="R002", first_name="Vikram",
                         last_name="Shah", email="v@x.com", student_status="Graduated"), format="json")
        self.assertEqual(len(self.client.get(self.url, {"search": "asha"}).data), 1)
        self.assertEqual(len(self.client.get(self.url, {"search": "Asha Rao"}).data), 1)
        self.assertEqual(len(self.client.get(self.url, {"search": "r002"}).data), 1)
        self.assertEqual(len(self.client.get(self.url, {"search": "zzz"}).data), 0)
        self.assertEqual(len(self.client.get(self.url, {"department": other.pk}).data), 1)
        self.assertEqual(len(self.client.get(self.url, {"status": "Active"}).data), 1)
        self.assertEqual(len(self.client.get(self.url, {"status": "graduated"}).data), 1)
        self.assertEqual(len(self.client.get(self.url, {"status": "Active", "department": other.pk}).data), 0)
        self.assertEqual(self.client.get(self.url, {"status": "bogus"}).status_code, 400)
        self.assertEqual(self.client.get(self.url, {"department": "abc"}).status_code, 400)

    def test_optional_pagination(self):
        self.create()
        r = self.client.get(self.url, {"page": 1, "page_size": 5})
        self.assertEqual(r.data["count"], 1)

    def test_error_responses_do_not_leak_internals(self):
        r = self.client.post(self.url, data="{bad json", content_type="application/json")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.data["status"], "error")


class DashboardTests(APITestCase):
    def test_summary_is_computed_from_data(self):
        d1, d2 = make_department(), make_department(is_active=False)
        for i, (st, d) in enumerate([("Active", d1), ("Active", d1), ("Inactive", d1), ("Graduated", d1)]):
            s = student_payload(d1, roll_number=f"R{i}", email=f"s{i}@x.com", student_status=st)
            s["department"] = d.pk
            Student.objects.create(**{**s, "department": d, "date_of_birth": date(2003, 1, 1),
                                      "admission_date": date(2022, 1, 1), "percentage": Decimal("50")})
        r = self.client.get(reverse("dashboard-summary"))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["total_departments"], 2)
        self.assertEqual(r.data["active_departments"], 1)
        self.assertEqual(r.data["total_students"], 4)
        self.assertEqual(r.data["active_students"], 2)
        self.assertEqual(r.data["inactive_students"], 1)
        self.assertEqual(r.data["graduated_students"], 1)
        counts = {x["id"]: x["student_count"] for x in r.data["department_wise_counts"]}
        self.assertEqual(counts[d1.pk], 4)
        self.assertEqual(counts[d2.pk], 0)

    def test_unknown_endpoint_returns_json_404(self):
        r = self.client.get("/api/nothing/")
        self.assertEqual(r.status_code, 404)
