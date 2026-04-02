from django.db import models

# Create your models here.
class Student(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)
    program = models.CharField(max_length=100)
    academic_load = models.IntegerField()

    def __str__(self):
        return self.name