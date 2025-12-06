from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework import status
from datetime import datetime
from .models import Student
from .serializers import StudentSerializer, StudentSignupSerializer, StudentLoginSerializer

# ========================================
# 🔐 Authentication Endpoints
# ========================================

@api_view(['POST'])
def signup_view(request):
    """
    Register a new student
    """
    serializer = StudentSignupSerializer(data=request.data)
    if serializer.is_valid():
        student = serializer.save()
        # Return student data without password
        response_data = StudentSerializer(student).data
        return Response({
            'message': 'Signup successful',
            'student': response_data
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def login_view(request):
    """
    Login with email and password
    """
    serializer = StudentLoginSerializer(data=request.data)
    if serializer.is_valid():
        email = serializer.validated_data['email']
        password = serializer.validated_data['password']
        
        try:
            student = Student.objects.get(email=email)
            # In production, use proper password hashing check
            if student.password == password:
                # Update last login
                student.last_login = datetime.now()
                student.save()
                
                # Return student data
                response_data = StudentSerializer(student).data
                return Response({
                    'message': 'Login successful',
                    'student': response_data
                }, status=status.HTTP_200_OK)
            else:
                return Response({
                    'error': 'Invalid credentials'
                }, status=status.HTTP_401_UNAUTHORIZED)
        except Student.DoesNotExist:
            return Response({
                'error': 'Invalid credentials'
            }, status=status.HTTP_401_UNAUTHORIZED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ========================================
# 학생 기본 CRUD
# ========================================

# --- 학생 목록 / 생성 ---
@api_view(['GET', 'POST'])
def student_list(request):
    if request.method == 'GET':
        students = Student.objects.all()
        serializer = StudentSerializer(students, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        many = isinstance(request.data, list)
        serializer = StudentSerializer(data=request.data, many=many)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

# --- 학생 상세 / 수정 / 삭제 ---
@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
def student_detail(request, student_pk):
    try:
        student = Student.objects.get(pk=student_pk)
    except Student.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = StudentSerializer(student)
        return Response(serializer.data)

    elif request.method in ['PUT', 'PATCH']:
        partial = (request.method == 'PATCH')
        serializer = StudentSerializer(student, data=request.data, partial=partial)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response(serializer.data)

    elif request.method == 'DELETE':
        student.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
