from django.db import models

class Attendance(models.Model):
    attendance_id = models.AutoField(primary_key=True)
    student = models.ForeignKey('accounts.Student', on_delete=models.CASCADE)
    date = models.DateField()
    status = models.CharField(max_length=10)
    reason = models.TextField(blank=True, null=True)
    check_in = models.TimeField(null=True, blank=True)
    check_out = models.TimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.student.name} - {self.date} ({self.status})"

class Evaluation(models.Model):
    evaluation_id = models.AutoField(primary_key=True)
    student = models.ForeignKey('accounts.Student', on_delete=models.CASCADE)
    evaluation_type = models.CharField(max_length=20)
    subject = models.CharField(max_length=50)
    score = models.FloatField(null=True, blank=True)
    passed = models.BooleanField(null=True, blank=True)
    date = models.DateField()

    def __str__(self):
        return f"{self.student.name} - {self.subject} ({self.score if self.score else '미응시'})"

class AlgorithmRecord(models.Model):
    algo_id = models.AutoField(primary_key=True)
    student = models.ForeignKey('accounts.Student', on_delete=models.CASCADE)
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
    student = models.ForeignKey('accounts.Student', on_delete=models.CASCADE, null=True, blank=True)
    title = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    category = models.CharField(max_length=20)
    created_by = models.CharField(max_length=20)
    reminder = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.title} ({self.category})"
