from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework import status
import datetime
from .models import Student
from .serializers import StudentSerializer, StudentSignupSerializer, StudentLoginSerializer

# ========================================
# 🔐 Authentication Endpoints
# ========================================

@api_view(['POST'])
@permission_classes([AllowAny])
def signup_view(request):
    """
    Register a new student
    """
    serializer = StudentSignupSerializer(data=request.data)
    if serializer.is_valid():
        student = serializer.save()
        
        # Generate JWT Token for auto-login
        import jwt
        import datetime
        from django.conf import settings
        
        # Use UTC to avoid timezone/clock skew issues
        now_utc = datetime.datetime.now(datetime.timezone.utc)
        payload = {
            'student_id': student.pk,
            'exp': now_utc + datetime.timedelta(days=7),
            'iat': now_utc
        }
        token = jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')

        # Return student data and token
        response_data = StudentSerializer(student).data
        return Response({
            'message': 'Signup successful',
            'student': response_data,
            'token': token
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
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
            # Verify password hash
            from django.contrib.auth.hashers import check_password
            if check_password(password, student.password):
                # Update last login
                student.last_login = datetime.datetime.now()
                student.save()
                
                # Generate JWT Token
                import jwt
                from django.conf import settings
                
                # Use UTC for JWT timestamps to avoid timezone errors
                now_utc = datetime.datetime.now(datetime.timezone.utc)
                payload = {
                    'student_id': student.pk,
                    'exp': now_utc + datetime.timedelta(days=7),  # Token valid for 7 days
                    'iat': now_utc
                }
                token = jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')

                # Return student data and token
                response_data = StudentSerializer(student).data
                return Response({
                    'message': 'Login successful',
                    'student': response_data,
                    'token': token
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


@api_view(['POST'])
@permission_classes([AllowAny])
def check_email(request):
    """
    Check if email already exists
    """
    email = request.data.get('email')
    if not email:
        return Response({'error': 'Email is required'}, status=status.HTTP_400_BAD_REQUEST)
    
    if Student.objects.filter(email=email).exists():
        return Response({'available': False, 'message': '이미 사용 중인 이메일입니다.'}, status=status.HTTP_200_OK)
    else:
        return Response({'available': True, 'message': '사용 가능한 이메일입니다.'}, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([AllowAny])
def check_nickname(request):
    """
    Check if nickname already exists
    """
    nickname = request.data.get('nickname')
    if not nickname:
        return Response({'error': 'Nickname is required'}, status=status.HTTP_400_BAD_REQUEST)
    
    if Student.objects.filter(nickname=nickname).exists():
        return Response({'available': False, 'message': '이미 사용 중인 닉네임입니다.'}, status=status.HTTP_200_OK)
    else:
        return Response({'available': True, 'message': '사용 가능한 닉네임입니다.'}, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([AllowAny])
def check_student_number(request):
    """
    Check if student_number already exists
    """
    student_number = request.data.get('student_number')
    if not student_number:
        return Response({'error': 'Student number is required'}, status=status.HTTP_400_BAD_REQUEST)
    
    if Student.objects.filter(student_number=student_number).exists():
        return Response({'available': False, 'message': '이미 등록된 학번입니다.'}, status=status.HTTP_200_OK)
    else:
        return Response({'available': True, 'message': '사용 가능한 학번입니다.'}, status=status.HTTP_200_OK)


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
@permission_classes([IsAuthenticated])
def student_detail(request, student_pk):
    try:
        student = Student.objects.get(pk=student_pk)
    except Student.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    # 본인만 수정 가능
    if request.method in ['PUT', 'PATCH', 'DELETE'] and request.user.pk != student_pk:
        return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)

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
