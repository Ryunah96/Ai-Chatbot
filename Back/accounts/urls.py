from django.urls import path
from . import views

urlpatterns = [
    # 🔐 Auth
    path('auth/signup/', views.signup_view),
    path('auth/login/', views.login_view),
    path('auth/check-email/', views.check_email),
    path('auth/check-nickname/', views.check_nickname),
    path('auth/check-student-number/', views.check_student_number),
    path('auth/find-password/', views.find_password),
    path('auth/change-password/', views.change_password),
    
    # 🧍 Student Basics
    path('students/', views.student_list),
    path('students/<int:student_pk>/', views.student_detail),
]
