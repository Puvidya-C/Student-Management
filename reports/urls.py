from django.urls import path

from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("students/", views.students, name="students"),
    path("students/add/", views.student_create, name="student_add"),
    path("students/<int:pk>/edit/", views.student_edit, name="student_edit"),
    path("students/<int:pk>/delete/", views.student_delete, name="student_delete"),
    path("students/<int:pk>/report/", views.student_report, name="student_report"),
    path("students/<int:pk>/report/pdf/", views.student_report_pdf, name="student_pdf"),
    path("settings/", views.settings_page, name="settings"),
    path("logout/", views.logout_page, name="logout"),
]
