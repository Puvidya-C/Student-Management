from django.test import TestCase
from django.urls import reverse

from .models import Student, SubjectMark


class StudentReportTests(TestCase):
    def setUp(self):
        self.student = Student.objects.create(
            roll_number="TEST-001",
            name="Taylor Example",
            email="taylor@example.edu",
            phone="+1 555 0100",
            department="Computer Science",
            year="2",
            semester="2",
        )
        SubjectMark.objects.create(
            student=self.student, subject="Algorithms", marks=80, max_marks=100
        )
        SubjectMark.objects.create(
            student=self.student, subject="Databases", marks=60, max_marks=100
        )

    def test_result_calculations_and_dashboard_sample_counts(self):
        self.assertEqual(self.student.total_marks, 140)
        self.assertEqual(self.student.percentage, 70)
        self.assertEqual(self.student.grade, "B")
        self.assertTrue(self.student.is_passed)

        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_students"], 121)
        self.assertEqual(response.context["passed_students"], 99)
        self.assertEqual(response.context["failed_students"], 22)
        self.assertEqual(response.context["reports_generated"], 100)

    def test_student_form_creates_student_and_subject_marks(self):
        response = self.client.post(
            reverse("student_add"),
            {
                "roll_number": "TEST-002",
                "name": "Morgan Sample",
                "email": "morgan@example.edu",
                "phone": "+1 555 0101",
                "department": "Design Studies",
                "year": "1",
                "semester": "1",
                "subjects-TOTAL_FORMS": "1",
                "subjects-INITIAL_FORMS": "0",
                "subjects-MIN_NUM_FORMS": "1",
                "subjects-MAX_NUM_FORMS": "1000",
                "subjects-0-subject": "Visual Design",
                "subjects-0-marks": "88",
                "subjects-0-max_marks": "100",
                "subjects-0-DELETE": "",
            },
        )
        self.assertRedirects(response, reverse("students"))
        created = Student.objects.get(roll_number="TEST-002")
        self.assertEqual(created.subjects.count(), 1)
        self.assertEqual(created.percentage, 88)

    def test_search_filter_edit_delete_and_pdf_routes(self):
        response = self.client.get(reverse("students"), {"q": "TEST-001", "result": "passed"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Taylor Example")

        pdf_response = self.client.get(
            reverse("student_pdf", kwargs={"pk": self.student.pk})
        )
        self.assertEqual(pdf_response.status_code, 200)
        self.assertEqual(pdf_response["Content-Type"], "application/pdf")
        self.assertTrue(pdf_response.content.startswith(b"%PDF"))

        self.assertEqual(
            self.client.get(
                reverse("student_edit", kwargs={"pk": self.student.pk})
            ).status_code,
            200,
        )
        response = self.client.post(
            reverse("student_delete", kwargs={"pk": self.student.pk})
        )
        self.assertRedirects(response, reverse("students"))
        self.assertFalse(Student.objects.filter(pk=self.student.pk).exists())
