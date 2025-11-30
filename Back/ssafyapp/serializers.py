from rest_framework import serializers
from .models import Student, Attendance, Evaluation, AlgorithmRecord, Schedule, ChatHistory

# 🧍 학생
class StudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = '__all__'


# 🕒 출결
class AttendanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attendance
        fields = '__all__'
        read_only_fields = ['attendance_id']

class ChatHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatHistory
        fields = '__all__'
        read_only_fields = ['history_id', 'created_at']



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


# 🔐 Authentication Serializers
class StudentSignupSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, min_length=4)
    confirm_password = serializers.CharField(write_only=True, required=True)
    
    class Meta:
        model = Student
        fields = ['name', 'generation', 'region', 'class_no', 'email', 'phone', 
                  'join_date', 'expected_graduation', 'status', 'student_number', 
                  'password', 'confirm_password']
    
    def validate(self, data):
        if data['password'] != data['confirm_password']:
            raise serializers.ValidationError("Passwords do not match")
        return data
    
    def create(self, validated_data):
        validated_data.pop('confirm_password')
        password = validated_data.pop('password')
        student = Student(**validated_data)
        student.password = password  # In production, use password hashing
        student.save()
        return student


class StudentLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

