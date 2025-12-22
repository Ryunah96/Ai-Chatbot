from django.urls import path
from . import views

urlpatterns = [
    # 🧠 학생별 연결된 정보 (Sub-resources) - Lists & Create
    path('students/<int:student_pk>/evaluations/', views.student_evaluations),
    path('students/<int:student_pk>/attendance/', views.student_attendance),
    path('students/<int:student_pk>/algorithms/', views.student_algorithms),
    path('students/<int:student_pk>/schedules/', views.student_schedules),

    # 🔧 개별 리소스 수정 / 삭제 (Detail Views)
    path('evaluations/<int:pk>/', views.evaluation_detail),
    path('attendance/<int:pk>/', views.attendance_detail),
    path('algorithms/<int:pk>/', views.algorithm_detail),
    path('schedules/<int:pk>/', views.schedule_detail),

    # 🧭 대시보드
    path('students/<int:student_pk>/dashboard/', views.student_dashboard),
    
    # 🤖 OCR 기반 출결 업로드
    path('students/<int:student_pk>/attendance/ocr/', views.attendance_ocr_upload),
]
