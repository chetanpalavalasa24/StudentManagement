"""Page views only render templates. The page JavaScript loads every record from the API."""
from django.shortcuts import render


def page(template, active):
    def view(request, pk=None):
        return render(request, f"portal/{template}", {"active": active, "pk": pk})
    return view


dashboard = page("dashboard.html", "dashboard")
department_list = page("department_list.html", "departments")
department_form = page("department_form.html", "departments")
department_detail = page("department_detail.html", "departments")
student_list = page("student_list.html", "students")
student_form = page("student_form.html", "students")
student_detail = page("student_detail.html", "students")
