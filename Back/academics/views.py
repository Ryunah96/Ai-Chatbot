from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from accounts.models import Student
from accounts.serializers import StudentSerializer
from .models import Attendance, Evaluation, AlgorithmRecord, Schedule
from .serializers import (
    AttendanceSerializer,
    EvaluationSerializer,
    AlgorithmRecordSerializer,
    ScheduleSerializer
)

# ========================================
# 학생별 연결된 정보 (Sub-resources)
# ========================================

# --- 학생별 평가 목록 / 생성 ---
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def student_evaluations(request, student_pk):
    # 권한 검사: 본인의 데이터만 조회/생성 가능
    if request.user.pk != student_pk:
        return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)

    try:
        student = Student.objects.get(pk=student_pk)
    except Student.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        evaluations = Evaluation.objects.filter(student=student)
        serializer = EvaluationSerializer(evaluations, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        data = request.data.copy()
        data['student'] = student_pk
        serializer = EvaluationSerializer(data=data)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

# --- 학생별 출결 목록 / 생성 ---
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def student_attendance(request, student_pk):
    if request.user.pk != student_pk:
        return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)

    try:
        student = Student.objects.get(pk=student_pk)
    except Student.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        attendance = Attendance.objects.filter(student=student)
        serializer = AttendanceSerializer(attendance, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        data = request.data.copy()
        data['student'] = student_pk
        serializer = AttendanceSerializer(data=data)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

# --- 학생별 알고리즘 목록 / 생성 ---
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def student_algorithms(request, student_pk):
    if request.user.pk != student_pk:
        return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)

    try:
        student = Student.objects.get(pk=student_pk)
    except Student.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        algorithms = AlgorithmRecord.objects.filter(student=student)
        serializer = AlgorithmRecordSerializer(algorithms, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        data = request.data.copy()
        data['student'] = student_pk
        serializer = AlgorithmRecordSerializer(data=data)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

# --- 학생별 일정 목록 / 생성 ---
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def student_schedules(request, student_pk):
    if request.user.pk != student_pk:
        return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)

    try:
        student = Student.objects.get(pk=student_pk)
    except Student.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        schedules = Schedule.objects.filter(student=student)
        serializer = ScheduleSerializer(schedules, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        data = request.data.copy()
        data['student'] = student_pk
        serializer = ScheduleSerializer(data=data)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

# ========================================
# 개별 리소스 수정 / 삭제 (Detail Views)
# ========================================

@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def evaluation_detail(request, pk):
    try:
        evaluation = Evaluation.objects.get(pk=pk)
        if evaluation.student != request.user:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
    except Evaluation.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = EvaluationSerializer(evaluation)
        return Response(serializer.data)

    elif request.method == 'PUT':
        serializer = EvaluationSerializer(evaluation, data=request.data, partial=True)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        evaluation.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def attendance_detail(request, pk):
    try:
        attendance = Attendance.objects.get(pk=pk)
        if attendance.student != request.user:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
    except Attendance.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = AttendanceSerializer(attendance)
        return Response(serializer.data)

    elif request.method == 'PUT':
        serializer = AttendanceSerializer(attendance, data=request.data, partial=True)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        attendance.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def algorithm_detail(request, pk):
    try:
        algorithm = AlgorithmRecord.objects.get(pk=pk)
        if algorithm.student != request.user:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
    except AlgorithmRecord.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = AlgorithmRecordSerializer(algorithm)
        return Response(serializer.data)

    elif request.method == 'PUT':
        serializer = AlgorithmRecordSerializer(algorithm, data=request.data, partial=True)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        algorithm.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def schedule_detail(request, pk):
    try:
        schedule = Schedule.objects.get(pk=pk)
        if schedule.student != request.user:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
    except Schedule.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = ScheduleSerializer(schedule)
        return Response(serializer.data)

    elif request.method == 'PUT':
        serializer = ScheduleSerializer(schedule, data=request.data, partial=True)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        schedule.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


# --- 학생 대시보드 (통합 정보) ---
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def student_dashboard(request, student_pk):
    if request.user.pk != student_pk:
        return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)

    try:
        student = Student.objects.get(pk=student_pk)
    except Student.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    # 평가
    evaluations = Evaluation.objects.filter(student=student)
    eval_serializer = EvaluationSerializer(evaluations, many=True)
    eval_data = eval_serializer.data

    # 출결
    attendance = Attendance.objects.filter(student=student)
    attend_serializer = AttendanceSerializer(attendance, many=True)
    attend_data = attend_serializer.data

    # 알고리즘
    algorithms = AlgorithmRecord.objects.filter(student=student)
    algo_serializer = AlgorithmRecordSerializer(algorithms, many=True)
    algo_data = algo_serializer.data

    # 일정
    schedules = Schedule.objects.filter(student=student)
    schedule_serializer = ScheduleSerializer(schedules, many=True)
    schedule_data = schedule_serializer.data

    # 통계 계산
    total_evaluations = evaluations.count()
    passed_evaluations = evaluations.filter(passed=True).count()
    pass_rate = (passed_evaluations / total_evaluations * 100) if total_evaluations > 0 else 0

    attendance_summary = {}
    for record in attendance:
        status_val = record.status
        attendance_summary[status_val] = attendance_summary.get(status_val, 0) + 1

    dashboard_data = {
        "student": StudentSerializer(student).data,
        "summary": {
            "evaluation_summary": {
                "total_evaluations": total_evaluations,
                "passed": passed_evaluations,
                "failed": total_evaluations - passed_evaluations,
                "pass_rate": round(pass_rate, 1)
            },
            "attendance_summary": attendance_summary,
            "algorithm_count": algorithms.count(),
            "schedule_count": schedules.count()
        },
        "evaluations": eval_data,
        "attendance_records": attend_data,
        "algorithm_records": algo_data,
        "schedules": schedule_data
    }

    return Response(dashboard_data, status=status.HTTP_200_OK)


# ========================================
# 🤖 OCR-Based Attendance Upload
# ========================================

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def attendance_ocr_upload(request, student_pk):
    """
    출결 캘린더 이미지를 업로드하여 OCR로 자동 파싱 및 등록
    
    Request:
        - image: File (multipart/form-data)
        - month: str (optional, e.g., "2025-07")
    
    Response:
        - success: bool
        - parsed_records: List of extracted attendance data
        - created_count: Number of records created
        - skipped_count: Number of records skipped (duplicates)
        - errors: List of validation errors
    """
    from .ocr_service import ocr_service
    
    # 권한 검사
    if request.user.pk != student_pk:
        return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
    
    try:
        student = Student.objects.get(pk=student_pk)
    except Student.DoesNotExist:
        return Response({'error': 'Student not found'}, status=status.HTTP_404_NOT_FOUND)
    
    # 이미지 파일 확인
    if 'image' not in request.FILES:
        return Response({
            'error': 'No image file provided'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    image_file = request.FILES['image']
    month = request.data.get('month', None)
    
    # 파일 크기 검증 (10MB 제한)
    if image_file.size > 10 * 1024 * 1024:
        return Response({
            'error': 'Image file too large (max 10MB)'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # 파일 형식 검증
    allowed_types = ['image/png', 'image/jpeg', 'image/jpg']
    if image_file.content_type not in allowed_types:
        return Response({
            'error': f'Invalid file type. Allowed: {", ".join(allowed_types)}'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # OCR 처리
        print(f"📸 OCR 처리 시작: {image_file.name} (크기: {image_file.size} bytes)")
        ocr_result = ocr_service.extract_attendance_data(image_file, month)
        
        if not ocr_result['success']:
            return Response({
                'success': False,
                'error': 'OCR processing failed',
                'details': ocr_result.get('errors', [])
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        parsed_records = ocr_result['records']
        ocr_errors = ocr_result.get('errors', [])
        
        print(f"✅ OCR 완료: {len(parsed_records)}개 레코드 추출")
        
        # DB에 저장
        created_count = 0
        skipped_count = 0
        save_errors = []
        
        for record in parsed_records:
            try:
                # 중복 체크 (같은 날짜에 이미 기록이 있는지)
                existing = Attendance.objects.filter(
                    student=student,
                    date=record['date']
                ).first()
                
                if existing:
                    skipped_count += 1
                    print(f"⏭️  중복 건너뜀: {record['date']}")
                    continue
                
                # 새 출결 기록 생성
                Attendance.objects.create(
                    student=student,
                    date=record['date'],
                    status=record['status'],
                    check_in=record.get('check_in') or None,
                    check_out=record.get('check_out') or None,
                    reason=record.get('reason', '')
                )
                created_count += 1
                print(f"✅ 생성: {record['date']} - {record['status']}")
                
            except Exception as e:
                error_msg = f"Failed to save record {record['date']}: {str(e)}"
                save_errors.append(error_msg)
                print(f"❌ {error_msg}")
        
        # 응답 반환
        return Response({
            'success': True,
            'parsed_records': parsed_records,
            'created_count': created_count,
            'skipped_count': skipped_count,
            'total_parsed': len(parsed_records),
            'ocr_errors': ocr_errors,
            'save_errors': save_errors
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        print(f"❌ OCR 업로드 실패: {e}")
        import traceback
        traceback.print_exc()
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

