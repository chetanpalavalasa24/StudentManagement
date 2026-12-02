from django.db.models import Count, Q
from django.db.models.deletion import ProtectedError
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from students.serializers import StudentSerializer
from students.views import filter_students

from .filters import parse_bool
from .models import Department
from .pagination import OptionalPagination
from .serializers import DepartmentSerializer


class DepartmentViewSet(viewsets.ModelViewSet):
    """
    GET    /api/departments/?search=&is_active=   list (search name/code, active filter)
    POST   /api/departments/                      create
    GET    /api/departments/{id}/                 retrieve
    PUT    /api/departments/{id}/                 update
    PATCH  /api/departments/{id}/                 partial update
    DELETE /api/departments/{id}/                 delete (blocked while students exist)
    GET    /api/departments/{id}/students/        students of one department
    """

    serializer_class = DepartmentSerializer
    pagination_class = OptionalPagination

    def get_queryset(self):
        qs = Department.objects.annotate(student_count=Count("students")).order_by("department_name")
        if self.action != "list":
            return qs
        params = self.request.query_params
        search = params.get("search", "").strip()
        if search:
            qs = qs.filter(Q(department_name__icontains=search) | Q(department_code__icontains=search))
        if params.get("is_active", "") != "":
            qs = qs.filter(is_active=parse_bool(params["is_active"]))
        return qs

    def destroy(self, request, *args, **kwargs):
        department = self.get_object()
        count = department.students.count()
        message = (
            f"Cannot delete department '{department.department_name}' because it has "
            f"{count} associated student(s). Transfer or delete the students first."
        )
        if count:
            return Response({"status": "error", "message": message, "errors": {"department": [message]}},
                            status=status.HTTP_400_BAD_REQUEST)
        try:
            department.delete()
        except ProtectedError:  # race-condition safety net (FK is on_delete=PROTECT)
            return Response({"status": "error", "message": message, "errors": {"department": [message]}},
                            status=status.HTTP_400_BAD_REQUEST)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["get"], url_path="students")
    def students(self, request, pk=None):
        department = self.get_object()
        qs = filter_students(department.students.select_related("department"), request.query_params,
                             allow_department=False)
        page = self.paginate_queryset(qs)
        if page is not None:
            return self.get_paginated_response(StudentSerializer(page, many=True).data)
        return Response(StudentSerializer(qs, many=True).data)
