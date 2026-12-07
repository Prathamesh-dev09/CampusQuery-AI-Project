from django.db import models
from django.contrib.auth.models import User
from pypdf import PdfReader
from docx import Document
import os


class CollegeDocument(models.Model):

    CATEGORY_CHOICES = [
        ("curriculum", "Curriculum"),
        ("notice", "Notice"),
        ("timetable", "Timetable"),
        ("circular", "Circular"),
        ("rules", "Rules and Regulations"),
        ("admission", "Admission"),
        ("library","Library"),
        ("scholarship","Scholarship"),
        ("placement","Placement"),
        ("other", "Other"),
    ]

    title = models.CharField(max_length=200)

    category = models.CharField(
        max_length=30,
        choices=CATEGORY_CHOICES,
        default="other"
    )

    pdf_file = models.FileField(
        upload_to="college_documents/"
    )

    extracted_text = models.TextField(
        blank=True
    )

    uploaded_at = models.DateTimeField(
        auto_now_add=True
    )

    def save(self, *args, **kwargs):

        super().save(*args, **kwargs)

        if not self.pdf_file:
            return

        try:

            extension = os.path.splitext(
                self.pdf_file.name
            )[1].lower()

            text = ""

            with self.pdf_file.open("rb") as file:

                # Extract PDF text
                if extension == ".pdf":

                    reader = PdfReader(file)

                    for page in reader.pages:

                        page_text = page.extract_text()

                        if page_text:
                            text += page_text + "\n"

                # Extract DOCX text
                elif extension == ".docx":

                    document = Document(file)

                    for paragraph in document.paragraphs:

                        if paragraph.text.strip():
                            text += paragraph.text + "\n"

                    # Extract text from tables
                    for table in document.tables:

                        for row in table.rows:

                            for cell in row.cells:

                                text += cell.text + " "

                            text += "\n"

                else:
                    print("Unsupported document format:", extension)
                    return

            if text != self.extracted_text:

                self.extracted_text = text

                CollegeDocument.objects.filter(
                    pk=self.pk
                ).update(
                    extracted_text=text
                )

            print(
                f"Document processed successfully: {self.title}"
            )

        except Exception as e:

            print("Document extraction error:", e)

    def __str__(self):
        return self.title


class StudentQuestion(models.Model):
    student = models.ForeignKey(
    User,
    on_delete=models.SET_NULL,
    null=True,
    blank=True
)
   
    

    question = models.TextField()

    answer = models.TextField(
        blank=True
    )

    asked_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.question