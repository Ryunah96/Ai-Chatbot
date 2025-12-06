from django.db import models

class ChatHistory(models.Model):
    history_id = models.AutoField(primary_key=True)
    student = models.ForeignKey('accounts.Student', on_delete=models.CASCADE)
    session_id = models.CharField(max_length=100, default='default')
    query = models.TextField()
    response = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.name} - {self.query[:20]}..."
