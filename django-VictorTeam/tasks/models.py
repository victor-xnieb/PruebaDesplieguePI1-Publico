from django.db import models


class Student(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)
    program = models.CharField(max_length=100)
    academic_load = models.PositiveIntegerField()
    first_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100, blank=True)
    email = models.EmailField(blank=True)
    phone_number = models.CharField(max_length=20, blank=True)
    document_name = models.CharField(max_length=255, blank=True)
    document_file = models.FileField(upload_to="student_documents/", blank=True)
    eps = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return f"{self.code} - {self.name}"

    def save(self, *args, **kwargs):
        if self.first_name or self.last_name:
            self.name = " ".join(part for part in [self.first_name, self.last_name] if part).strip()
        if self.document_name and not self.code:
            self.code = self.document_name
        super().save(*args, **kwargs)
