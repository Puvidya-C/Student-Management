from decimal import Decimal

from django.db import migrations, models
import django.db.models.deletion


def add_demo_students(apps, schema_editor):
    Student = apps.get_model("reports", "Student")
    SubjectMark = apps.get_model("reports", "SubjectMark")
    samples = [
        ("STU-2401", "Olivia Bennett", "olivia.bennett@northstar.edu", "Computer Science", "4", "4", [("Data Structures", 92), ("Web Development", 88), ("Database Systems", 95)]),
        ("STU-2402", "Ethan Parker", "ethan.parker@northstar.edu", "Information Systems", "3", "3", [("Networks", 76), ("Cloud Computing", 82), ("Security", 79)]),
        ("STU-2403", "Amara Johnson", "amara.johnson@northstar.edu", "Computer Science", "2", "2", [("Programming", 86), ("Mathematics", 91), ("Design", 84)]),
        ("STU-2404", "Noah Williams", "noah.williams@northstar.edu", "Business Analytics", "2", "2", [("Statistics", 28), ("Economics", 53), ("Analytics", 41)]),
        ("STU-2405", "Sofia Martinez", "sofia.martinez@northstar.edu", "Information Systems", "1", "1", [("Foundations", 73), ("Mathematics", 68), ("Communication", 81)]),
    ]
    for roll, name, email, department, year, semester, subjects in samples:
        student = Student.objects.create(
            roll_number=roll,
            name=name,
            email=email,
            phone="+1 (555) 014-2080",
            department=department,
            year=year,
            semester=semester,
        )
        SubjectMark.objects.bulk_create(
            [
                SubjectMark(
                    student=student,
                    subject=subject,
                    marks=Decimal(str(marks)),
                    max_marks=Decimal("100"),
                )
                for subject, marks in subjects
            ]
        )

    first_names = [
        "Avery", "Mia", "Lucas", "Harper", "Leo", "Grace", "Henry", "Nora",
        "Eli", "Zoe", "Miles", "Ivy",
    ]
    last_names = [
        "Anderson", "Brooks", "Carter", "Diaz", "Ellis", "Foster", "Green",
        "Hayes", "Irwin", "Jones",
    ]
    departments = [
        "Computer Science",
        "Information Systems",
        "Business Analytics",
        "Design Studies",
    ]
    students = []
    for number in range(6, 121):
        index = number - 6
        is_passing = number <= 99
        semester = str((number - 1) % 4 + 1)
        students.append(
            Student(
                roll_number=f"STU-{2400 + number}",
                name=f"{first_names[index % len(first_names)]} "
                f"{last_names[(index // len(first_names)) % len(last_names)]}",
                email=f"student{number:03d}@northstar.edu",
                phone=f"+1 (555) 014-{number:04d}",
                department=departments[index % len(departments)],
                year=str((number - 1) % 4 + 1),
                semester=semester,
            )
        )
    Student.objects.bulk_create(students)
    generated_students = {
        student.roll_number: student
        for student in Student.objects.filter(roll_number__gte="STU-2406")
    }
    marks = []
    for number in range(6, 121):
        student = generated_students[f"STU-{2400 + number}"]
        is_passing = number <= 99
        scores = [78 + number % 18, 68 + number % 25, 82 + number % 15]
        if not is_passing:
            scores = [20 + number % 12, 35 + number % 15, 40 + number % 18]
        marks.extend(
            [
                SubjectMark(
                    student=student,
                    subject=subject,
                    marks=Decimal(str(score)),
                    max_marks=Decimal("100"),
                )
                for subject, score in zip(
                    ["Foundations", "Applied Studies", "Research Project"], scores
                )
            ]
        )
    SubjectMark.objects.bulk_create(marks)


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Student",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("roll_number", models.CharField(max_length=24, unique=True)),
                ("name", models.CharField(max_length=120)),
                ("email", models.EmailField(max_length=254)),
                ("phone", models.CharField(max_length=24)),
                ("department", models.CharField(max_length=100)),
                ("year", models.CharField(choices=[("1", "First year"), ("2", "Second year"), ("3", "Third year"), ("4", "Fourth year")], max_length=1)),
                ("semester", models.CharField(choices=[("1", "Semester 1"), ("2", "Semester 2"), ("3", "Semester 3"), ("4", "Semester 4")], max_length=1)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"ordering": ["name", "roll_number"]},
        ),
        migrations.CreateModel(
            name="SubjectMark",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("subject", models.CharField(max_length=100)),
                ("marks", models.DecimalField(decimal_places=2, max_digits=6)),
                ("max_marks", models.DecimalField(decimal_places=2, default=100, max_digits=6)),
                ("student", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="subjects", to="reports.student")),
            ],
            options={"ordering": ["id"]},
        ),
        migrations.RunPython(add_demo_students, migrations.RunPython.noop),
    ]
