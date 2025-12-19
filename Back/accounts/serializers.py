from rest_framework import serializers
from .models import Student

class StudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = '__all__'

class StudentSignupSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, min_length=4)
    confirm_password = serializers.CharField(write_only=True, required=True)
    
    class Meta:
        model = Student
        fields = ['name', 'generation', 'region', 'class_no', 'email', 'phone', 
                  'join_date', 'expected_graduation', 'status', 'student_number', 
                  'nickname', 'password', 'confirm_password']
    
    def validate(self, data):
        if data['password'] != data['confirm_password']:
            raise serializers.ValidationError("Passwords do not match")
        
        if Student.objects.filter(nickname=data.get('nickname')).exists():
            raise serializers.ValidationError({"nickname": "이미 사용 중인 닉네임입니다."})
            
        return data
    
    def create(self, validated_data):
        from django.contrib.auth.hashers import make_password
        
        validated_data.pop('confirm_password')
        password = validated_data.pop('password')
        student = Student(**validated_data)
        student.password = make_password(password)  # Hash the password
        student.save()
        return student

class StudentLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
