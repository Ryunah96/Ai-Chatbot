from django.db import models

# Create your models here.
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


    def __str__(self):
        return f"{self.name} ({self.region} {self.class_no})"
class Attendance(models.Model):
    attendance_id = models.AutoField(primary_key=True)
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    date = models.DateField()
    status = models.CharField(max_length=10)
    reason = models.TextField(blank=True, null=True)
    # registered_at = models.DateTimeField()

    def __str__(self):
        return f"{self.student.name} - {self.date} ({self.status})"
class Evaluation(models.Model):
    evaluation_id = models.AutoField(primary_key=True)
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    evaluation_type = models.CharField(max_length=20)
    subject = models.CharField(max_length=50)
    score = models.FloatField(null=True, blank=True)
    # grade = models.CharField(max_length=10)
    passed = models.BooleanField(null=True, blank=True)
    date = models.DateField()

    def __str__(self):
            return f"{self.student.name} - {self.subject} ({self.score if self.score else '미응시'})"
class AlgorithmRecord(models.Model):
    algo_id = models.AutoField(primary_key=True)
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    problem_title = models.CharField(max_length=200)
    platform = models.CharField(max_length=50)
    language = models.CharField(max_length=30)
    difficulty = models.CharField(max_length=20)
    code = models.TextField()
    uploaded_at = models.DateTimeField()

    def __str__(self):
        return f"{self.problem_title} ({self.platform})"
class Schedule(models.Model):
    schedule_id = models.AutoField(primary_key=True)
    student = models.ForeignKey(Student, on_delete=models.CASCADE, null=True, blank=True)
    title = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    category = models.CharField(max_length=20)
    created_by = models.CharField(max_length=20)
    reminder = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.title} ({self.category})"

class ChatHistory(models.Model):
    history_id = models.AutoField(primary_key=True)
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    session_id = models.CharField(max_length=100, default='default')
    query = models.TextField()
    response = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.name} - {self.query[:20]}..."
