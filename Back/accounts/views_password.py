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
