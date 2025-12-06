from django.urls import path
from . import views

urlpatterns = [
    # 🔐 Auth
    path('auth/signup/', views.signup_view),
    path('auth/login/', views.login_view),
    
    # 🧍 Student Basics
    path('students/', views.student_list),
    path('students/<int:student_pk>/', views.student_detail),
]
