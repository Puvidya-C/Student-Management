from decimal import Decimal

from django.db import models


class Student(models.Model):
    class Year(models.TextChoices):
        FIRST = "1", "First year"
        SECOND = "2", "Second year"
        THIRD = "3", "Third year"
        FOURTH = "4", "Fourth year"

    class Semester(models.TextChoices):
        ONE = "1", "Semester 1"
        TWO = "2", "Semester 2"
        THREE = "3", "Semester 3"
        FOUR = "4", "Semester 4"

    roll_number = models.CharField(max_length=24, unique=True)
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=24)
    department = models.CharField(max_length=100)
    year = models.CharField(max_length=1, choices=Year.choices)
    semester = models.CharField(max_length=1, choices=Semester.choices)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name", "roll_number"]

    def __str__(self):
        return f"{self.name} ({self.roll_number})"

    @property
    def total_marks(self):
        return sum((subject.marks for subject in self.subjects.all()), Decimal("0"))

    @property
    def maximum_marks(self):
        return sum((subject.max_marks for subject in self.subjects.all()), Decimal("0"))

    @property
    def percentage(self):
        if not self.maximum_marks:
            return Decimal("0")
        return (self.total_marks * Decimal("100") / self.maximum_marks).quantize(
            Decimal("0.01")
        )

    @property
    def grade(self):
        percentage = self.percentage
        if percentage >= 90:
            return "A+"
        if percentage >= 80:
            return "A"
        if percentage >= 70:
            return "B"
        if percentage >= 60:
            return "C"
        if percentage >= 50:
            return "D"
        return "F"

    @property
    def is_passed(self):
        subjects = list(self.subjects.all())
        return bool(subjects) and self.percentage >= 40 and all(
            subject.marks * 100 >= subject.max_marks * 35 for subject in subjects
        )


class SubjectMark(models.Model):
    student = models.ForeignKey(
        Student, related_name="subjects", on_delete=models.CASCADE
    )
    subject = models.CharField(max_length=100)
    marks = models.DecimalField(max_digits=6, decimal_places=2)
    max_marks = models.DecimalField(max_digits=6, decimal_places=2, default=100)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.subject}: {self.marks}/{self.max_marks}"
