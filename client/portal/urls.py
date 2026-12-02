from django.urls import path

from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("departments/", views.department_list, name="department-list"),
    path("departments/new/", views.department_form, name="department-add"),
    path("departments/<int:pk>/", views.department_detail, name="department-detail"),
    path("departments/<int:pk>/edit/", views.department_form, name="department-edit"),
    path("students/", views.student_list, name="student-list"),
    path("students/new/", views.student_form, name="student-add"),
    path("students/<int:pk>/", views.student_detail, name="student-detail"),
    path("students/<int:pk>/edit/", views.student_form, name="student-edit"),
]
