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
    path('attendance/', views.attendance_list),
    path('algorithms/', views.algorithm_list),
    path('schedules/', views.schedule_list),
]
