
@api_view(['POST'])
@permission_classes([AllowAny])
def find_password(request):
    """
    Find password by email and name
    For demo purposes, this resets the password to a temporary one.
    """
    email = request.data.get('email')
    name = request.data.get('name')
    
    if not email or not name:
        return Response({'error': 'Email and Name are required'}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        student = Student.objects.get(email=email, name=name)
        
        # for Demo: Generate temporary password
        import random
        import string
        
        # simple random password
        chars = string.ascii_letters + string.digits + "!@#"
        temp_password = ''.join(random.choice(chars) for _ in range(10))
        
        # Hash password
        from django.contrib.auth.hashers import make_password
        student.password = make_password(temp_password)
        student.save()
        
        return Response({
            'success': True, 
            'message': f'임시 비밀번호가 발급되었습니다: {temp_password}'
        }, status=status.HTTP_200_OK)
        
    except Student.DoesNotExist:
        return Response({'error': '일치하는 사용자 정보를 찾을 수 없습니다.'}, status=status.HTTP_404_NOT_FOUND)
