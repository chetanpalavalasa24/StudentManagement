from django.urls import include, path
from rest_framework.routers import DefaultRouter

from departments.views import DepartmentViewSet
from students.views import StudentViewSet

from . import views

router = DefaultRouter()
router.register("departments", DepartmentViewSet, basename="department")
router.register("students", StudentViewSet, basename="student")

urlpatterns = [
    path("api/dashboard/summary/", views.dashboard_summary, name="dashboard-summary"),
    path("api/", include(router.urls)),
]

handler404 = "StudentManagementProject.views.api_not_found"
handler500 = "StudentManagementProject.views.api_server_error"
