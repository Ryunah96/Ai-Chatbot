from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework import status
from .models import Student, Attendance, Evaluation, AlgorithmRecord, Schedule
from .serializers import (
    StudentSerializer,
    AttendanceSerializer,
    EvaluationSerializer,
    AlgorithmRecordSerializer,
    ScheduleSerializer,
)
# --- 전역 평가 목록 / 생성 ---
@api_view(['GET', 'POST'])
def evaluation_list(request):
    if request.method == 'GET':
        qs = Evaluation.objects.all()
        serializer = EvaluationSerializer(qs, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        # 전역 엔드포인트에서는 JSON 안에 student를 반드시 넘겨야 함
        many = isinstance(request.data, list)
        serializer = EvaluationSerializer(data=request.data, many=many)
        if serializer.is_valid(raise_exception=True):
            serializer.save()   # 주의: 여기서는 student를 URL로 받지 않으므로 JSON에 포함되어야 함
            return Response(serializer.data, status=status.HTTP_201_CREATED)

# --- 전역 출결 목록 / 생성 ---
@api_view(['GET', 'POST'])
def attendance_list(request):
    if request.method == 'GET':
        qs = Attendance.objects.all()
        serializer = AttendanceSerializer(qs, many=True)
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
        qs = AlgorithmRecord.objects.all()
        serializer = AlgorithmRecordSerializer(qs, many=True)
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
        qs = Schedule.objects.all()
        serializer = ScheduleSerializer(qs, many=True)
        return Response(serializer.data)
    elif request.method == 'POST':
        many = isinstance(request.data, list)
        serializer = ScheduleSerializer(data=request.data, many=many)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)


# 🧍 학생 목록 / 생성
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


# 🧍 학생 상세 / 수정 / 삭제
@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
def student_detail(request, student_pk):
    try:
        student = Student.objects.get(pk=student_pk)
    except Student.DoesNotExist:
        return Response({'error': '해당 학생을 찾을 수 없습니다.'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = StudentSerializer(student)
        return Response(serializer.data)

    elif request.method in ['PUT', 'PATCH']:
        serializer = StudentSerializer(student, data=request.data, partial=(request.method == 'PATCH'))
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response(serializer.data)

    elif request.method == 'DELETE':
        student.delete()
        return Response({'delete': f'학생 {student.name} 삭제 완료'}, status=status.HTTP_204_NO_CONTENT)


# ================================
# ✅ 학생별 연결된 리소스들
# ================================

# 🧠 학생별 성적 목록 / 생성
@api_view(['GET', 'POST'])
def student_evaluations(request, student_pk):
    try:
        student = Student.objects.get(pk=student_pk)
    except Student.DoesNotExist:
        return Response({'error': '학생을 찾을 수 없습니다.'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        evals = Evaluation.objects.filter(student=student)
        serializer = EvaluationSerializer(evals, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        many = isinstance(request.data, list)
        serializer = EvaluationSerializer(data=request.data, many=many)
        if serializer.is_valid(raise_exception=True):
            serializer.save(student=student)
            return Response(serializer.data, status=status.HTTP_201_CREATED)


# 🕒 학생별 출결 목록 / 생성
@api_view(['GET', 'POST'])
def student_attendance(request, student_pk):
    try:
        student = Student.objects.get(pk=student_pk)
    except Student.DoesNotExist:
        return Response({'error': '학생을 찾을 수 없습니다.'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        records = Attendance.objects.filter(student=student)
        serializer = AttendanceSerializer(records, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        many = isinstance(request.data, list)
        serializer = AttendanceSerializer(data=request.data, many=many)
        if serializer.is_valid(raise_exception=True):
            serializer.save(student=student)
            return Response(serializer.data, status=status.HTTP_201_CREATED)


# 💻 학생별 알고리즘 기록 / 생성
@api_view(['GET', 'POST'])
def student_algorithms(request, student_pk):
    try:
        student = Student.objects.get(pk=student_pk)
    except Student.DoesNotExist:
        return Response({'error': '학생을 찾을 수 없습니다.'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        records = AlgorithmRecord.objects.filter(student=student)
        serializer = AlgorithmRecordSerializer(records, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        many = isinstance(request.data, list)
        serializer = AlgorithmRecordSerializer(data=request.data, many=many)
        if serializer.is_valid(raise_exception=True):
            serializer.save(student=student)
            return Response(serializer.data, status=status.HTTP_201_CREATED)


# 📅 학생별 일정 / 생성
@api_view(['GET', 'POST'])
def student_schedules(request, student_pk):
    try:
        student = Student.objects.get(pk=student_pk)
    except Student.DoesNotExist:
        return Response({'error': '학생을 찾을 수 없습니다.'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        schedules = Schedule.objects.filter(student=student)
        serializer = ScheduleSerializer(schedules, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        many = isinstance(request.data, list)
        serializer = ScheduleSerializer(data=request.data, many=many)
        if serializer.is_valid(raise_exception=True):
            serializer.save(student=student)
            return Response(serializer.data, status=status.HTTP_201_CREATED)

# 🧭 학생 종합 대시보드 (요약 포함)
from datetime import datetime

@api_view(['GET'])
def student_dashboard(request, student_pk):
    try:
        student = Student.objects.get(pk=student_pk)
    except Student.DoesNotExist:
        return Response({'error': '학생을 찾을 수 없습니다.'}, status=status.HTTP_404_NOT_FOUND)

    # 🔹 각 데이터 조회
    evaluations = Evaluation.objects.filter(student=student)
    attendance = Attendance.objects.filter(student=student)
    algorithms = AlgorithmRecord.objects.filter(student=student)
    schedules = Schedule.objects.filter(student=student)

    # 🔹 직렬화
    student_data = StudentSerializer(student).data
    eval_data = EvaluationSerializer(evaluations, many=True).data
    attend_data = AttendanceSerializer(attendance, many=True).data
    algo_data = AlgorithmRecordSerializer(algorithms, many=True).data
    schedule_data = ScheduleSerializer(schedules, many=True).data

    # ======================================================
    # ✅ 1️⃣ 이번 달 출결 요약 (출석/조퇴/결석)
    # ======================================================
    now = datetime.now()
    current_year = now.year
    current_month = now.month

    this_month_records = attendance.filter(date__year=current_year, date__month=current_month)
    attendance_summary = {
        "month": f"{current_year}-{str(current_month).zfill(2)}",
        "total_records": this_month_records.count(),
        "출석": this_month_records.filter(status="출석").count(),
        "조퇴": this_month_records.filter(status="조퇴").count(),
        "결석": this_month_records.filter(status="결석").count(),
    }

    # ======================================================
    # ✅ 2️⃣ 평가 통계 (합격/불합격 수, 합격률)
    # ======================================================
    total_evals = evaluations.count()
    passed_count = evaluations.filter(passed=True).count()
    failed_count = evaluations.filter(passed=False).count()

    evaluation_summary = {
        "total_evaluations": total_evals,
        "passed_count": passed_count,
        "failed_count": failed_count,
        "pass_rate": round((passed_count / total_evals * 100), 1) if total_evals > 0 else 0.0
    }

    # ======================================================
    # ✅ 3️⃣ 전체 통합 응답
    # ======================================================
    dashboard_data = {
        "student_info": student_data,
        "summary": {
            "attendance_summary": attendance_summary,
            "evaluation_summary": evaluation_summary
        },
        "evaluations": eval_data,
        "attendance_records": attend_data,
        "algorithm_records": algo_data,
        "schedules": schedule_data
    }

    return Response(dashboard_data, status=status.HTTP_200_OK)
