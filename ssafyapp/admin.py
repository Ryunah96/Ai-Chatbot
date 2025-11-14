from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Student, Attendance, Evaluation, AlgorithmRecord, Schedule

# 🧍 Student 관리자
@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('student_id', 'name', 'generation', 'region', 'class_no', 'email', 'status','student_number')
    search_fields = ('name', 'email', 'region')
    list_filter = ('generation', 'region', 'status')


#  Attendance 관리자
@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('attendance_id', 'student', 'date', 'status', 'reason')
    list_filter = ('status', 'date')
    search_fields = ('student__name',)


# 🧠 Evaluation 관리자
@admin.register(Evaluation)
class EvaluationAdmin(admin.ModelAdmin):
    list_display = ('evaluation_id', 'student', 'evaluation_type', 'subject', 'score', 'passed', 'date')
    list_filter = ('evaluation_type', 'passed')
    search_fields = ('student__name', 'subject')


# 💻 AlgorithmRecord 관리자
@admin.register(AlgorithmRecord)
class AlgorithmRecordAdmin(admin.ModelAdmin):
    list_display = ('algo_id', 'student', 'problem_title', 'platform', 'language', 'difficulty', 'uploaded_at')
    search_fields = ('problem_title', 'student__name', 'platform')
    list_filter = ('platform', 'difficulty')


# 📅 Schedule 관리자
@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ('schedule_id', 'student', 'title', 'category', 'start_date', 'end_date', 'created_by', 'reminder')
    list_filter = ('category', 'created_by', 'reminder')
    search_fields = ('title', 'student__name')
