import uuid
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from datetime import date
from django.utils import timezone
from django.http import StreamingHttpResponse
from accounts.models import Student
from academics.models import Attendance, Evaluation, AlgorithmRecord, Schedule
from .models import ChatHistory
from .serializers import ChatHistorySerializer

# ========================================
# 🤖 RAG Chatbot Endpoint
# ========================================

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def chatbot_view(request):
    """
    RAG 기반 챗봇 응답 생성 (사용자 데이터 포함)
    """
    from .rag_service import rag_service
    
    query = request.data.get('query', '')
    student_id = request.data.get('student_id')
    # session_id 처리 로직 개선
    session_id = request.data.get('session_id')
    
    # 세션 ID가 없거나 'default'인 경우 새로운 UUID 생성
    if not session_id or session_id == 'default':
        session_id = str(uuid.uuid4())
        is_new_session = True
    else:
        is_new_session = False
    
    if not query:
        return Response({
            'error': 'Query is required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # 사용자 컨텍스트 생성
    user_context = None
    student = request.user  # JWTAuth로 인증된 사용자 사용

    if student:
        try:
            # 1. 출결 (최근 1년 데이터 확보 - 월별 그룹화 적용)
            attendance = Attendance.objects.filter(student=student).order_by('-date')[:365]
            
            # 월별 데이터 그룹화
            from collections import defaultdict
            att_by_month = defaultdict(list)
            for a in attendance:
                # "2025년 10월" 형식의 키 생성
                month_key = a.date.strftime("%Y년 %m월")
                status_show = '임의결석' if a.status == '결석' else a.status
                row = f"- {a.date}: {status_show} ({a.reason or '-'})"
                att_by_month[month_key].append(row)
            
            # 텍스트 변환 (월별 헤더 추가)
            att_text_list = []
            # 최신 월부터 출력되도록 키 정렬 (내림차순)
            sorted_months = sorted(att_by_month.keys(), reverse=True)
            for month in sorted_months:
                att_text_list.append(f"\n[{month}]")
                att_text_list.extend(att_by_month[month])
            
            att_text = "\n".join(att_text_list)
            
            # 2. 일정 (오늘 이후 50개)
            schedules = Schedule.objects.filter(student=student, end_date__gte=timezone.now()).order_by('start_date')[:50]
            sch_text = "\n".join([f"- {s.start_date.strftime('%Y-%m-%d')} ~ {s.end_date.strftime('%Y-%m-%d')}: {s.title} ({s.category}) | 내용: {s.description or '-'}" for s in schedules])
            
            # 3. 평가 (최근 100개 - 평가 유형별로 그룹화)
            evaluations = Evaluation.objects.filter(student=student).order_by('-date')[:100]
            
            # 평가 유형별로 분류 (공백 포함/불포함 모두 처리)
            subject_evals = [e for e in evaluations if '과목' in e.evaluation_type and '평가' in e.evaluation_type]
            monthly_evals = [e for e in evaluations if '월말' in e.evaluation_type and '평가' in e.evaluation_type]
            
            # 텍스트 변환 - 유형별로 명확히 구분
            eval_text_parts = []
            
            if subject_evals:
                eval_text_parts.append("[과목평가]")
                for e in subject_evals:
                    eval_text_parts.append(f"- {e.subject}: {e.score}점 ({'Pass' if e.passed else 'Fail'})")
            
            if monthly_evals:
                eval_text_parts.append("\n[월말평가]")
                for e in monthly_evals:
                    eval_text_parts.append(f"- {e.subject}: {e.score}점 ({'Pass' if e.passed else 'Fail'})")
            
            eval_text = "\n".join(eval_text_parts)
            
            # 🔍 디버그: DB 데이터 확인
            print(f"\n{'='*60}")
            print(f"📊 [DB에서 조회한 평가 데이터]")
            print(f"총 평가 개수: {evaluations.count()}개")
            for e in evaluations:
                print(f"  - {e.date} | {e.evaluation_type} | {e.subject} | {e.score}점 | {'합격' if e.passed else '불합격'}")
            print(f"\n📝 [평가 유형별 그룹화]")
            print(f"  - 과목평가: {len(subject_evals)}회")
            for e in subject_evals:
                print(f"    * {e.date} | {e.subject}: {e.score}점 ({'합격' if e.passed else '불합격'})")
            print(f"  - 월말평가: {len(monthly_evals)}회")
            for e in monthly_evals:
                print(f"    * {e.date} | {e.subject}: {e.score}점 ({'합격' if e.passed else '불합격'})")
            print(f"\n📤 [챗봇에 전달되는 최종 텍스트]")
            print(eval_text)
            print(f"{'='*60}\n")
            
            # 평가 통과/응시 횟수 계산
            subject_total = len(subject_evals)
            subject_passed = sum(1 for e in subject_evals if e.passed)
            monthly_total = len(monthly_evals)
            monthly_passed = sum(1 for e in monthly_evals if e.passed)
            
            # 트랙별 목표 설정
            # 시뮬레이션: 전공/비전공 두 가지 경우 모두 계산하여 제공
            
            def get_status_msg(current, goal):
                if current >= goal:
                    return "✅ 이미 충족! (목표 달성)"
                else:
                    remaining = goal - current
                    return f"⚠️ {remaining}회 더 통과 필요 (목표 {goal}회)"
            
            # 1. 전공자 기준 (과목 7 / 월말 4)
            major_subject_status = get_status_msg(subject_passed, 7)
            major_monthly_status = get_status_msg(monthly_passed, 4)
            
            # 2. 비전공자 기준 (과목 6 / 월말 3)
            non_major_subject_status = get_status_msg(subject_passed, 6)
            non_major_monthly_status = get_status_msg(monthly_passed, 3)
            
            current_track_display = f"{student.track} (기준 적용됨)" if student.track else "미설정 (아래 시뮬레이션 참고)"
            
            # 평가 요약 정보 추가 (듀얼 시뮬레이션)
            eval_summary = f"""
📊 [평가 통과 현황 요약]
- 현재 통과: 과목 {subject_passed}회 / 월말 {monthly_passed}회
- 현재 설정된 트랙: {current_track_display}

[트랙별 상태 시뮬레이션]
1. 전공자 기준 (과목 7회/월말 4회):
   - 과목: {major_subject_status}
   - 월말: {major_monthly_status}
2. 비전공자 기준 (과목 6회/월말 3회):
   - 과목: {non_major_subject_status}
   - 월말: {non_major_monthly_status}
"""

            
            # 4. 알고리즘 (최근 50개)
            # 4. 알고리즘 (최근 100개 - 통계 분석용 데이터 확보)
            algorithms = AlgorithmRecord.objects.filter(student=student).order_by('-uploaded_at')[:100]
            
            # --- 알고리즘 통계 분석 (Streak & Monthly) ---
            algo_dates = sorted(list(set([a.uploaded_at.date() for a in algorithms])))
            
            # Streak 계산
            current_streak = 0
            max_streak = 0
            temp_streak = 0
            
            if algo_dates:
                # Max Streak
                for i in range(len(algo_dates)):
                    if i == 0:
                        temp_streak = 1
                    else:
                        diff = (algo_dates[i] - algo_dates[i-1]).days
                        if diff == 1:
                            temp_streak += 1
                        else:
                            max_streak = max(max_streak, temp_streak)
                            temp_streak = 1
                max_streak = max(max_streak, temp_streak)
                
                # Current Streak (오늘 포함 여부 확인)
                today = timezone.now().date()
                last_date = algo_dates[-1]
                
                diff_from_today = (today - last_date).days
                
                if diff_from_today <= 1: # 오늘이나 어제 풀었으면 스트릭 유지 중
                    # 역순으로 체크
                    current_streak = 1
                    for i in range(len(algo_dates)-2, -1, -1):
                        if (algo_dates[i+1] - algo_dates[i]).days == 1:
                            current_streak += 1
                        else:
                            break
                else:
                    current_streak = 0
            
            # 월별 풀이량
            algo_monthly_count = defaultdict(int)
            for a in algorithms:
                key = a.uploaded_at.strftime("%Y년 %m월")
                algo_monthly_count[key] += 1
                
            algo_stats_text = f"""
[알고리즘 분석 정보]
- 총 풀이 문제 수 (최근): {len(algorithms)}개
- 현재 연속 풀이일(Current Streak): {current_streak}일
- 최대 연속 풀이일(Max Streak): {max_streak}일
- 월별 풀이 현황: {dict(algo_monthly_count)}
"""

            # --- 평가 성적 분석 (Average & Pass Rate) ---
            subject_scores = [e.score for e in subject_evals]
            monthly_scores = [e.score for e in monthly_evals]
            
            avg_subject = sum(subject_scores) / len(subject_scores) if subject_scores else 0
            avg_monthly = sum(monthly_scores) / len(monthly_scores) if monthly_scores else 0
            
            # 합격률 계산
            subject_rate = (subject_passed / subject_total * 100) if subject_total > 0 else 0
            monthly_rate = (monthly_passed / monthly_total * 100) if monthly_total > 0 else 0
            
            total_eval_count = subject_total + monthly_total
            total_passed_count = subject_passed + monthly_passed
            total_rate = (total_passed_count / total_eval_count * 100) if total_eval_count > 0 else 0
            
            eval_stats_text = f"""
[평가 성적 분석]
- 과목평가 평균 점수: {avg_subject:.1f}점 (총 {len(subject_scores)}회)
- 월말평가 평균 점수: {avg_monthly:.1f}점 (총 {len(monthly_scores)}회)
- 전체 합격률: {total_rate:.1f}% (총 {total_eval_count}회 응시 중 {total_passed_count}회 통과)
- 과목평가 합격률: {subject_rate:.1f}% (총 {subject_total}회 응시 중 {subject_passed}회 통과)
- 월말평가 합격률: {monthly_rate:.1f}% (총 {monthly_total}회 응시 중 {monthly_passed}회 통과)
- 최근 성적 추이: {"상승세" if len(subject_scores) > 1 and subject_scores[0] >= subject_scores[1] else "보합/하락"} (최신순 비교)
"""

            algo_text_list = [f"- {a.problem_title} ({a.platform}): {a.difficulty}" for a in algorithms[:50]] # 목록은 50개만
            algo_text = "\n".join(algo_text_list)


            # 🛠️ 알고리즘 코드 검색 로직 (사용자가 특정 문제 코드를 요청한 경우)
            algo_code_context = ""
            target_algo = None
            
            # 쿼리에 문제 제목이 포함되어 있는지 확인
            for algo in algorithms:
                # 제목이 2글자 이상이고 쿼리에 포함된 경우
                if len(algo.problem_title) >= 2 and algo.problem_title in query:
                    target_algo = algo
                    break
            
            if target_algo:
                algo_code_context = f"""
[선택한 문제 코드]
제목: {target_algo.problem_title} ({target_algo.platform})
언어: {target_algo.language}
난이도: {target_algo.difficulty}
코드:
{target_algo.code}
"""
                print(f"✅ 알고리즘 코드 발견: {target_algo.problem_title}")
            # 최종 컨텍스트 조립
            user_context = f"""
[사용자 기본 정보]
이름: {student.name}
학번: {student.student_id}
트랙: {student.track or '미설정'}

{eval_summary}

{eval_stats_text}

[나의 일정]
{sch_text or '기록 없음'}

[출결 기록 (최근 1년 월별 요약)]
{att_text or '기록 없음'}

[평가 기록 (최근 100개)]
{eval_text or '기록 없음'}

{algo_stats_text}

[알고리즘 문제 풀이 목록 (최근 50개)]
{algo_text or '기록 없음'}
{algo_code_context}
"""
        except Student.DoesNotExist:
            pass
        except Exception as e:
            print(f"사용자 데이터 조회 실패: {e}")

        try:
            # 스트리밍 응답 생성을 위한 제너레이터 함수
            def stream_response():
                full_response = ""
                track_update = None
                
                try:
                    for chunk in rag_service.chat_stream(query, user_context):
                        full_response += chunk
                        yield chunk
                    
                    # 응답에서 TRACK_UPDATE 마커 추출
                    import re
                    match = re.search(r'\[TRACK_UPDATE:(전공|비전공)\]', full_response)
                    if match:
                        track_update = match.group(1)
                        # 마커 제거한 응답을 최종 저장
                        full_response = re.sub(r'\[TRACK_UPDATE:(전공|비전공)\]', '', full_response).strip()
                        print(f"✅ 트랙 정보 감지: {track_update}")
                    
                    # 스트림이 끝나면 DB에 저장
                    if student:
                        try:
                            # track 업데이트
                            if track_update:
                                student.track = track_update
                                student.save()
                                print(f"✅ 트랙 정보 DB 저장 완료: {track_update}")
                            
                            # 대화 기록 저장
                            ChatHistory.objects.create(
                                student=student,
                                session_id=session_id,
                                query=query,
                                response=full_response
                            )
                        except Exception as e:
                            print(f"대화 기록 저장 실패: {e}")
                except Exception as e:
                    yield f"\n[에러 발생: {str(e)}]"

            response = StreamingHttpResponse(stream_response(), content_type='text/plain')
            # 세션 ID를 커스텀 헤더로 전달
            response['X-Session-ID'] = session_id
            return response
        except Exception as e:
            return Response({
                'error': str(e),
                'response': '죄송합니다. 응답 생성 중 오류가 발생했습니다.'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def chat_history_list(request):
    try:
        # Get all history for student
        history = ChatHistory.objects.filter(student=request.user).order_by('-created_at')
        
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
@permission_classes([IsAuthenticated])
def chat_session_detail(request, session_id):
    try:
        messages = ChatHistory.objects.filter(session_id=session_id).order_by('created_at')
        serializer = ChatHistorySerializer(messages, many=True)
        return Response(serializer.data)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def chat_history_delete(request, pk):
    try:
        history = ChatHistory.objects.get(pk=pk)
        history.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    except ChatHistory.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def chat_session_delete(request, session_id):
    try:
        ChatHistory.objects.filter(session_id=session_id).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
