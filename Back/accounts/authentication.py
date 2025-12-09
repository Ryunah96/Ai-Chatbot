import jwt
from django.conf import settings
from rest_framework import authentication
from rest_framework import exceptions
from .models import Student

class JWTAuthentication(authentication.BaseAuthentication):
    def authenticate(self, request):
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            print("Configured JWTAuthentication: No Authorization header found")
            return None

        try:
            # "Bearer <token>" 형식 예상
            print(f"DEBUG: Auth Header: {auth_header}")
            token = auth_header.split(' ')[1]
            # Add leeway for small clock skews
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'], options={"leeway": 60})
            print(f"DEBUG: Token decoded successfully for user {payload['student_id']}")
        except IndexError:
            print("DEBUG: Token prefix missing")
            raise exceptions.AuthenticationFailed('Token prefix missing')
        except jwt.ExpiredSignatureError:
            print("DEBUG: Token expired")
            raise exceptions.AuthenticationFailed('Token expired')
        except jwt.InvalidTokenError as e:
            print(f"DEBUG: Invalid token: {e}")
            raise exceptions.AuthenticationFailed('Invalid token')

        try:
            student = Student.objects.get(pk=payload['student_id'])
        except Student.DoesNotExist:
            print("DEBUG: User not found")
            raise exceptions.AuthenticationFailed('No such user')

        # DRF의 request.user에 student 객체를 할당
        return (student, None)
