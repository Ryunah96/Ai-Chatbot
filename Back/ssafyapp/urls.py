from django.urls import path
from . import views

urlpatterns = [
    # 🧍 학생 CRUD
    path('students/', views.student_list),
    path('students/<int:student_pk>/', views.student_detail),

    # 🧠 학생별 연결된 정보
    path('students/<int:student_pk>/evaluations/', views.student_evaluations),
    path('students/<int:student_pk>/attendance/', views.student_attendance),
    path('students/<int:student_pk>/algorithms/', views.student_algorithms),
    path('students/<int:student_pk>/schedules/', views.student_schedules),

    # 🧭 대시보드
    path('students/<int:student_pk>/dashboard/', views.student_dashboard),

    # ✅ 전체 목록 (전역 CRUD)
    path('evaluations/', views.evaluation_list),
    path('evaluations/<int:pk>/', views.evaluation_detail),
    path('attendance/', views.attendance_list),
    path('attendance/<int:pk>/', views.attendance_detail),
    path('algorithms/', views.algorithm_list),
    path('algorithms/<int:pk>/', views.algorithm_detail),
    path('schedules/', views.schedule_list),
    path('schedules/<int:pk>/', views.schedule_detail),

    # 🔐 Authentication
    path('auth/signup/', views.signup_view),
    path('auth/login/', views.login_view),
    
    # 🤖 Chatbot
    path('chatbot/', views.chatbot_view),
    path('chat/history/<int:student_pk>/', views.chat_history_list),
    path('chat/session/<str:session_id>/', views.chat_session_detail),
    path('chat/history/delete/<int:pk>/', views.chat_history_delete),
    path('chat/session/delete/<str:session_id>/', views.chat_session_delete),
]
