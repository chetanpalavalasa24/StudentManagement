from django.db.models import Count, Q
from django.http import JsonResponse
from rest_framework.decorators import api_view
from rest_framework.response import Response

from departments.models import Department
from students.models import Student


@api_view(["GET"])
def dashboard_summary(request):
    """GET /api/dashboard/summary/ - every figure is computed live from MySQL."""
    students = Student.objects
    departments = (
        Department.objects.annotate(student_count=Count("students"))
        .order_by("department_name")
        .values("id", "department_name", "department_code", "is_active", "student_count")
    )
    return Response(
        {
            "total_departments": Department.objects.count(),
            "active_departments": Department.objects.filter(is_active=True).count(),
            "inactive_departments": Department.objects.filter(is_active=False).count(),
            "total_students": students.count(),
            "active_students": students.filter(student_status=Student.Status.ACTIVE).count(),
            "inactive_students": students.filter(student_status=Student.Status.INACTIVE).count(),
            "graduated_students": students.filter(student_status=Student.Status.GRADUATED).count(),
            "department_wise_counts": list(departments),
        }
    )


def api_not_found(request, exception=None):
    return JsonResponse(
        {"status": "error", "message": "The requested endpoint was not found.", "errors": {}},
        status=404,
    )


def api_server_error(request):
    return JsonResponse(
        {"status": "error", "message": "An unexpected server error occurred.", "errors": {}},
        status=500,
    )
