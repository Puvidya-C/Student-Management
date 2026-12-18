from django.contrib import admin

from .models import Student, SubjectMark


class SubjectMarkInline(admin.TabularInline):
    model = SubjectMark
    extra = 1


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("roll_number", "name", "department", "year", "semester")
    search_fields = ("roll_number", "name", "department")
    inlines = [SubjectMarkInline]
