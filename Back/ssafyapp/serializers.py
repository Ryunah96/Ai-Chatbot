from rest_framework import serializers
from .models import Student, Attendance, Evaluation, AlgorithmRecord, Schedule

# 🧍 학생
class StudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = '__all__'


# 🕒 출결
class AttendanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attendance
        fields = ['attendance_id', 'date', 'status', 'reason']
        read_only_fields = ['attendance_id']



# 🧠 평가
class EvaluationSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.name', read_only=True)

    class Meta:
        model = Evaluation
        fields = '__all__'


# 💻 알고리즘 풀이 기록
class AlgorithmRecordSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.name', read_only=True)

    class Meta:
        model = AlgorithmRecord
        fields = '__all__'


# 📅 일정
class ScheduleSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.name', read_only=True)

    class Meta:
        model = Schedule
        fields = '__all__'
