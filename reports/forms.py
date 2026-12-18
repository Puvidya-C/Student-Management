from django import forms
from django.forms import inlineformset_factory

from .models import Student, SubjectMark


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            "roll_number",
            "name",
            "email",
            "phone",
            "department",
            "year",
            "semester",
        ]
        widgets = {
            "roll_number": forms.TextInput(attrs={"placeholder": "e.g. SR-2025-001"}),
            "name": forms.TextInput(attrs={"placeholder": "Student's full name"}),
            "email": forms.EmailInput(attrs={"placeholder": "student@college.edu"}),
            "phone": forms.TextInput(attrs={"placeholder": "+1 (555) 000-0000"}),
            "department": forms.TextInput(attrs={"placeholder": "e.g. Computer Science"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"
        for name in ("year", "semester"):
            self.fields[name].widget.attrs["class"] = "form-select"


class SubjectMarkForm(forms.ModelForm):
    class Meta:
        model = SubjectMark
        fields = ["subject", "marks", "max_marks"]
        widgets = {
            "subject": forms.TextInput(attrs={"placeholder": "Subject name"}),
            "marks": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
            "max_marks": forms.NumberInput(attrs={"min": "1", "step": "0.01"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"

    def clean(self):
        cleaned_data = super().clean()
        marks = cleaned_data.get("marks")
        maximum = cleaned_data.get("max_marks")
        if marks is not None and maximum is not None and marks > maximum:
            self.add_error("marks", "Marks cannot exceed the maximum marks.")
        return cleaned_data


SubjectMarkFormSet = inlineformset_factory(
    Student,
    SubjectMark,
    form=SubjectMarkForm,
    extra=1,
    can_delete=True,
    min_num=1,
    validate_min=True,
)
