from django.urls import path
from . import views

urlpatterns = [
    # 🤖 Chatbot
    path('chatbot/', views.chatbot_view),
    path('chat/history/<int:student_pk>/', views.chat_history_list),
    path('chat/session/<str:session_id>/', views.chat_session_detail),
    path('chat/history/delete/<int:pk>/', views.chat_history_delete),
    path('chat/session/delete/<str:session_id>/', views.chat_session_delete),
]
