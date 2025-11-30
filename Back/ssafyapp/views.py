from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework import status
from .models import Student, Attendance, Evaluation, AlgorithmRecord, Schedule, ChatHistory
from .serializers import (
    StudentSerializer,
    AttendanceSerializer,
    EvaluationSerializer,
    AlgorithmRecordSerializer,
    ScheduleSerializer,
    ChatHistorySerializer,
    StudentSignupSerializer,
    StudentLoginSerializer,
)
# --- 전역 평가 목록 / 생성 ---
@api_view(['GET', 'POST'])
def evaluation_list(request):
    if request.method == 'GET':
        evaluations = Evaluation.objects.all()
        serializer = EvaluationSerializer(evaluations, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        many = isinstance(request.data, list)
        serializer = EvaluationSerializer(data=request.data, many=many)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

# --- 전역 출결 목록 / 생성 ---
@api_view(['GET', 'POST'])
def attendance_list(request):
    if request.method == 'GET':
        attendance = Attendance.objects.all()
        serializer = AttendanceSerializer(attendance, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        many = isinstance(request.data, list)
        serializer = AttendanceSerializer(data=request.data, many=many)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

# --- 전역 알고리즘 목록 / 생성 ---
@api_view(['GET', 'POST'])
def algorithm_list(request):
    if request.method == 'GET':
        algorithms = AlgorithmRecord.objects.all()
        serializer = AlgorithmRecordSerializer(algorithms, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        many = isinstance(request.data, list)
        serializer = AlgorithmRecordSerializer(data=request.data, many=many)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

# --- 전역 일정 목록 / 생성 ---
@api_view(['GET', 'POST'])
def schedule_list(request):
    if request.method == 'GET':
        schedules = Schedule.objects.all()
        serializer = ScheduleSerializer(schedules, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        many = isinstance(request.data, list)
        serializer = ScheduleSerializer(data=request.data, many=many)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

# ========================================
# 학생 관련 API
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

# --- 학생별 평가 목록 / 생성 ---
@api_view(['GET', 'POST'])
def student_evaluations(request, student_pk):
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
def student_attendance(request, student_pk):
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
def student_algorithms(request, student_pk):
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
def student_schedules(request, student_pk):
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

# --- 학생 대시보드 (통합 정보) ---
@api_view(['GET'])
def student_dashboard(request, student_pk):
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
                from datetime import datetime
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
# 🤖 RAG Chatbot Endpoint
# ========================================

@api_view(['POST'])
def chatbot_view(request):
    """
    RAG 기반 챗봇 응답 생성 (사용자 데이터 포함)
    """
    from .rag_service import rag_service
    
    query = request.data.get('query', '')
    student_id = request.data.get('student_id')
    
    if not query:
        return Response({
            'error': 'Query is required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # 사용자 컨텍스트 생성
    user_context = None
    if student_id:
        try:
            student = Student.objects.get(pk=student_id)
            
            # 1. 출결 (최근 10개)
            attendance = Attendance.objects.filter(student=student).order_by('-date')[:10]
            att_text = "\n".join([f"- {a.date}: {a.status} ({a.reason or '-'})" for a in attendance])
            
            # 2. 일정 (오늘 이후 10개)
            from datetime import date
            schedules = Schedule.objects.filter(student=student, end_date__gte=date.today()).order_by('start_date')[:10]
            sch_text = "\n".join([f"- {s.start_date} ~ {s.end_date}: {s.title} ({s.category})" for s in schedules])
            
            # 3. 평가 (최근 10개)
            evaluations = Evaluation.objects.filter(student=student).order_by('-date')[:10]
            eval_text = "\n".join([f"- {e.subject} ({e.evaluation_type}): {e.score}점 ({'Pass' if e.passed else 'Fail'})" for e in evaluations])
            
            # 4. 알고리즘 (최근 5개)
            algorithms = AlgorithmRecord.objects.filter(student=student).order_by('-uploaded_at')[:5]
            algo_text = "\n".join([f"- {a.problem_title} ({a.platform}): {a.difficulty}" for a in algorithms])

            user_context = f"""
[학생 프로필]
이름: {student.name}
지역: {student.region}
반: {student.class_no}

[나의 출결 기록]
{att_text or '기록 없음'}

[나의 일정]
{sch_text or '기록 없음'}

[나의 성적/평가]
{eval_text or '기록 없음'}

[나의 알고리즘 풀이]
{algo_text or '기록 없음'}
"""
        except Student.DoesNotExist:
            pass
        except Exception as e:
            print(f"사용자 데이터 조회 실패: {e}")

    try:
        # RAG 서비스로 응답 생성 (사용자 컨텍스트 전달)
        response = rag_service.chat(query, user_context)
        
        # 대화 기록 저장
        session_id = request.data.get('session_id', 'default')
        if student_id:
            try:
                student = Student.objects.get(pk=student_id)
                ChatHistory.objects.create(
                    student=student,
                    session_id=session_id,
                    query=query,
                    response=response
                )
            except Exception as e:
                print(f"대화 기록 저장 실패: {e}")

        return Response({
            'response': response
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            'error': str(e),
            'response': '죄송합니다. 응답 생성 중 오류가 발생했습니다.'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ========================================
# 📝 Detail Views (Retrieve, Update, Delete)
# ========================================

@api_view(['GET', 'PUT', 'DELETE'])
def evaluation_detail(request, pk):
    try:
        evaluation = Evaluation.objects.get(pk=pk)
    except Evaluation.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = EvaluationSerializer(evaluation)
        return Response(serializer.data)

    elif request.method == 'PUT':
        serializer = EvaluationSerializer(evaluation, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        evaluation.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['GET', 'PUT', 'DELETE'])
def attendance_detail(request, pk):
    try:
        attendance = Attendance.objects.get(pk=pk)
    except Attendance.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = AttendanceSerializer(attendance)
        return Response(serializer.data)

    elif request.method == 'PUT':
        serializer = AttendanceSerializer(attendance, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        attendance.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['GET', 'PUT', 'DELETE'])
def algorithm_detail(request, pk):
    try:
        algorithm = AlgorithmRecord.objects.get(pk=pk)
    except AlgorithmRecord.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = AlgorithmRecordSerializer(algorithm)
        return Response(serializer.data)

    elif request.method == 'PUT':
        serializer = AlgorithmRecordSerializer(algorithm, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        algorithm.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['GET', 'PUT', 'DELETE'])
def schedule_detail(request, pk):
    try:
        schedule = Schedule.objects.get(pk=pk)
    except Schedule.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = ScheduleSerializer(schedule)
        return Response(serializer.data)

    elif request.method == 'PUT':
        serializer = ScheduleSerializer(schedule, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        schedule.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['GET'])
def chat_history_list(request, student_pk):
    try:
        # Get all history for student
        history = ChatHistory.objects.filter(student_id=student_pk).order_by('-created_at')
        
        # Group by session_id
        sessions = {}
        for item in history:
            session_id = item.session_id
            if session_id not in sessions:
                sessions[session_id] = {
                    'session_id': session_id,
                    'first_query': item.query,
                    'message_count': 0,
                    'created_at': item.created_at
                }
            sessions[session_id]['message_count'] += 1
            # Keep the earliest created_at for this session
            if item.created_at < sessions[session_id]['created_at']:
                sessions[session_id]['created_at'] = item.created_at
        
        # Convert to list and sort by created_at
        session_list = sorted(sessions.values(), key=lambda x: x['created_at'], reverse=True)
        
        return Response(session_list)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def chat_session_detail(request, session_id):
    try:
        messages = ChatHistory.objects.filter(session_id=session_id).order_by('created_at')
        serializer = ChatHistorySerializer(messages, many=True)
        return Response(serializer.data)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['DELETE'])
def chat_history_delete(request, pk):
    try:
        history = ChatHistory.objects.get(pk=pk)
        history.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    except ChatHistory.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)


@api_view(['DELETE'])
def chat_session_delete(request, session_id):
    try:
        ChatHistory.objects.filter(session_id=session_id).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
