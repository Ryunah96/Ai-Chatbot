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


@api_view(['POST'])
@permission_classes([AllowAny])
def find_password(request):
    """
    Find password by email and name
    Sends a temporary password to the user's email.
    """
    email = request.data.get('email')
    name = request.data.get('name')
    
    if not email or not name:
        return Response({'error': 'Email and Name are required'}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        student = Student.objects.get(email=email, name=name)
        
        # 1. Generate temporary password
        import random
        import string
        
        # simple random password
        chars = string.ascii_letters + string.digits + "!@#"
        temp_password = ''.join(random.choice(chars) for _ in range(10))
        
        # 2. Hash password and Save
        from django.contrib.auth.hashers import make_password
        student.password = make_password(temp_password)
        student.save()
        
        # 3. Send Email
        from django.core.mail import send_mail
        from django.conf import settings
        
        subject = '[Alpha SSAFY] 임시 비밀번호 발급 안내'
        message = f"""
        안녕하세요, {student.name}님.
        
        요청하신 임시 비밀번호가 발급되었습니다.
        아래 비밀번호로 로그인 후, 반드시 비밀번호를 변경해 주세요.
        
        임시 비밀번호: {temp_password}
        
        감사합니다.
        Alpha SSAFY 드림.
        """
        
        # Send mail (fail_silently=False to see errors in development)
        send_mail(
            subject,
            message,
            'noreply@alphassafy.com',  # From email
            [student.email],           # To email
            fail_silently=False,
        )
        
        return Response({
            'message': f'이메일({student.email})로 임시 비밀번호가 전송되었습니다. 메일함을 확인해주세요.'
        }, status=status.HTTP_200_OK)
        
    except Student.DoesNotExist:
        return Response({'error': '일치하는 사용자 정보를 찾을 수 없습니다.'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        # Email sending failed
        return Response({'error': f'이메일 전송 중 오류가 발생했습니다: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def change_password(request):
    """
    Change user password
    """
    student = request.user
    old_password = request.data.get('old_password')
    new_password = request.data.get('new_password')
    
    if not old_password or not new_password:
        return Response({'error': 'Old password and New password are required'}, status=status.HTTP_400_BAD_REQUEST)
    
    from django.contrib.auth.hashers import check_password, make_password
    
    # 1. Verify old password
    if not check_password(old_password, student.password):
        return Response({'error': '현재 비밀번호가 일치하지 않습니다.'}, status=status.HTTP_400_BAD_REQUEST)
    
    # 2. Update to new password
    student.password = make_password(new_password)
    student.save()
    
    return Response({'message': '비밀번호가 성공적으로 변경되었습니다.'}, status=status.HTTP_200_OK)
