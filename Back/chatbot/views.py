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
        
    print(f"DEBUG: chatbot_view received query: {query}, session_id: {session_id}")
    
    if not query:
        return Response({
            'error': 'Query is required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # 사용자 컨텍스트 생성
    user_context = None
    student = request.user  # JWTAuth로 인증된 사용자 사용

    if student:
        try:
            # 1. 출결 (최근 10개)
            attendance = Attendance.objects.filter(student=student).order_by('-date')[:10]
            # '결석'을 '임의결석'으로 변환하여 AI가 일관되게 인식하도록 처리
            att_text = "\n".join([f"- {a.date}: {'임의결석' if a.status == '결석' else a.status} ({a.reason or '-'})" for a in attendance])
            
            # 2. 일정 (오늘 이후 10개)
            schedules = Schedule.objects.filter(student=student, end_date__gte=timezone.now()).order_by('start_date')[:10]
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
            # 스트리밍 응답 생성을 위한 제너레이터 함수
            def stream_response():
                full_response = ""
                try:
                    for chunk in rag_service.chat_stream(query, user_context):
                        full_response += chunk
                        yield chunk
                    
                    # 스트림이 끝나면 DB에 저장
                    if student:
                        try:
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
