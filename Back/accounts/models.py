from django.db import models

class Student(models.Model):
    student_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=50)
    generation = models.IntegerField()
    region = models.CharField(max_length=50)
    class_no = models.CharField(max_length=10)
    email = models.EmailField(max_length=100)
    phone = models.CharField(max_length=20)
    join_date = models.DateField()
    expected_graduation = models.DateField()
    status = models.CharField(max_length=20)
    student_number = models.CharField(max_length=20, unique=True, null=True, blank=True)
    password = models.CharField(max_length=255, null=True, blank=True)
    last_login = models.DateTimeField(null=True, blank=True)
    nickname = models.CharField(max_length=50, null=True, blank=True)
    track = models.CharField(
        max_length=10, 
        null=True, 
        blank=True,
        choices=[('전공', '전공'), ('비전공', '비전공')],
        help_text="교육 트랙: 전공/비전공"
    )

    def __str__(self):
        return f"{self.name} ({self.region} {self.class_no})"

    @property
    def is_authenticated(self):
        return True
