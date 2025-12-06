from rest_framework import serializers
from .models import Attendance, Evaluation, AlgorithmRecord, Schedule

class AttendanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attendance
        fields = '__all__'
        read_only_fields = ['attendance_id']

class EvaluationSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.name', read_only=True)

    class Meta:
        model = Evaluation
        fields = '__all__'

class AlgorithmRecordSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.name', read_only=True)

    class Meta:
        model = AlgorithmRecord
        fields = '__all__'

class ScheduleSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.name', read_only=True)

    class Meta:
        model = Schedule
        fields = '__all__'
