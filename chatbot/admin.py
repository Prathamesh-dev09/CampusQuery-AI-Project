from django.contrib import admin
from .models import CollegeDocument, StudentQuestion


@admin.register(CollegeDocument)
class CollegeDocumentAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "category",
        "uploaded_at",
    )

    list_filter = ("category",)

    search_fields = (
        "title",
        "extracted_text",
    )


@admin.register(StudentQuestion)
class StudentQuestionAdmin(admin.ModelAdmin):
    list_display = (
        "student",
        "question",
        "asked_at",
    )

    search_fields = (
        "question",
        "answer",
    )