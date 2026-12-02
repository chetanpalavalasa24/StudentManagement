from django.db.models import Q
from rest_framework import viewsets

from departments.filters import parse_int
from departments.pagination import OptionalPagination
from rest_framework.exceptions import ValidationError

from .models import Student
from .serializers import StudentSerializer


def filter_students(qs, params, allow_department=True):
    """Apply ?search= ?department= ?status= to a Student queryset."""
    search = params.get("search", "").strip()
    for term in search.split():  # every word must match name or roll number
        qs = qs.filter(
            Q(first_name__icontains=term) | Q(last_name__icontains=term) | Q(roll_number__icontains=term)
        )
    if allow_department and params.get("department", "") != "":
        qs = qs.filter(department_id=parse_int(params["department"], "department"))
    status = params.get("status", params.get("student_status", "")).strip()
    if status:
        valid = {c.lower(): c for c in Student.Status.values}
        if status.lower() not in valid:
            raise ValidationError({"status": [f"Choose one of: {', '.join(Student.Status.values)}."]})
        qs = qs.filter(student_status=valid[status.lower()])
    return qs


class StudentViewSet(viewsets.ModelViewSet):
    """
    GET    /api/students/?search=&department=&status=   list / search / filter
    POST   /api/students/                               create
    GET    /api/students/{id}/                          retrieve
    PUT    /api/students/{id}/                          update
    PATCH  /api/students/{id}/                          partial update / transfer
    DELETE /api/students/{id}/                          delete
    """

    serializer_class = StudentSerializer
    pagination_class = OptionalPagination

    def get_queryset(self):
        qs = Student.objects.select_related("department").order_by("roll_number")
        if self.action == "list":
            qs = filter_students(qs, self.request.query_params)
        return qs
