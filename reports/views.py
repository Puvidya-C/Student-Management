from io import BytesIO

from django.contrib import messages
from django.db import transaction
from django.db.models import Count, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from .forms import StudentForm, SubjectMarkFormSet
from .models import Student


def dashboard(request):
    records = Student.objects.prefetch_related("subjects")
    total = records.count()
    passed = sum(1 for student in records if student.is_passed)
    reports_generated = sum(1 for student in records if student.subjects.all())
    by_semester = []
    for semester, label in Student.Semester.choices:
        students = [student for student in records if student.semester == semester]
        by_semester.append(
            {
                "label": label,
                "passed": sum(1 for student in students if student.is_passed),
                "failed": sum(1 for student in students if not student.is_passed),
                "average": round(
                    sum((float(student.percentage) for student in students), 0)
                    / len(students),
                    1,
                )
                if students
                else 0,
            }
        )
    context = {
        "total_students": total,
        "passed_students": passed,
        "failed_students": total - passed,
        "pass_rate": round(passed * 100 / total) if total else 0,
        "reports_generated": round(reports_generated * 100 / total) if total else 0,
        "recent_students": records.order_by("-created_at")[:5],
        "chart_data": by_semester,
    }
    return render(request, "reports/dashboard.html", context)


def students(request):
    query = request.GET.get("q", "").strip()
    result = request.GET.get("result", "")
    records = Student.objects.prefetch_related("subjects")
    if query:
        records = records.filter(
            Q(name__icontains=query)
            | Q(roll_number__icontains=query)
            | Q(department__icontains=query)
        )
    if result in ("passed", "failed"):
        records = [student for student in records if student.is_passed == (result == "passed")]
    else:
        records = list(records)
    return render(
        request,
        "reports/students.html",
        {"students": records, "query": query, "result_filter": result},
    )


def _student_form_page(request, student=None):
    is_edit = student is not None
    if request.method == "POST":
        form = StudentForm(request.POST, instance=student)
        formset = SubjectMarkFormSet(request.POST, instance=student)
        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                saved_student = form.save()
                formset.instance = saved_student
                formset.save()
            messages.success(
                request,
                f"{saved_student.name}'s student record was "
                f"{'updated' if is_edit else 'created'} successfully.",
            )
            return redirect("students")
    else:
        form = StudentForm(instance=student)
        formset = SubjectMarkFormSet(instance=student)
    return render(
        request,
        "reports/student_form.html",
        {"form": form, "formset": formset, "is_edit": is_edit, "student": student},
    )


def student_create(request):
    return _student_form_page(request)


def student_edit(request, pk):
    return _student_form_page(request, get_object_or_404(Student, pk=pk))


def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == "POST":
        name = student.name
        student.delete()
        messages.success(request, f"{name}'s student record was deleted.")
    return redirect("students")


def student_report(request, pk):
    student = get_object_or_404(Student.objects.prefetch_related("subjects"), pk=pk)
    return render(
        request,
        "reports/report_card.html",
        {"student": student, "today": timezone.localdate()},
    )


def student_report_pdf(request, pk):
    student = get_object_or_404(Student.objects.prefetch_related("subjects"), pk=pk)
    output = BytesIO()
    document = SimpleDocTemplate(
        output, pagesize=A4, rightMargin=48, leftMargin=48, topMargin=48, bottomMargin=48
    )
    styles = getSampleStyleSheet()
    story = [
        Paragraph("NORTHSTAR COLLEGE", styles["Title"]),
        Paragraph("OFFICIAL STUDENT PERFORMANCE REPORT", styles["Heading2"]),
        Spacer(1, 18),
        Paragraph(f"<b>Student:</b> {student.name}", styles["BodyText"]),
        Paragraph(f"<b>Roll number:</b> {student.roll_number}", styles["BodyText"]),
        Paragraph(
            f"<b>Department:</b> {student.department} &nbsp;&nbsp; "
            f"<b>Year:</b> {student.get_year_display()} &nbsp;&nbsp; "
            f"<b>Semester:</b> {student.get_semester_display()}",
            styles["BodyText"],
        ),
        Spacer(1, 18),
    ]
    rows = [["Subject", "Marks obtained", "Maximum marks"]]
    rows.extend(
        [[mark.subject, str(mark.marks), str(mark.max_marks)] for mark in student.subjects.all()]
    )
    rows.append(["Total", str(student.total_marks), str(student.maximum_marks)])
    table = Table(rows, colWidths=[260, 100, 100])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17264b")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#edf4ff")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#dce4ef")),
                ("PADDING", (0, 0), (-1, -1), 9),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
            ]
        )
    )
    story.extend(
        [
            table,
            Spacer(1, 18),
            Paragraph(
                f"<b>Percentage:</b> {student.percentage}% &nbsp;&nbsp; "
                f"<b>Grade:</b> {student.grade} &nbsp;&nbsp; "
                f"<b>Result:</b> {'PASS' if student.is_passed else 'FAIL'}",
                styles["Heading3"],
            ),
            Spacer(1, 48),
            Paragraph(f"Generated on {timezone.localdate().strftime('%B %d, %Y')}", styles["BodyText"]),
        ]
    )
    document.build(story)
    response = HttpResponse(output.getvalue(), content_type="application/pdf")
    response["Content-Disposition"] = (
        f'attachment; filename="student-report-{student.roll_number}.pdf"'
    )
    return response


def settings_page(request):
    return render(request, "reports/settings.html")


def logout_page(request):
    return render(request, "reports/logout.html")
