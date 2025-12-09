from django.urls import path
from . import views

urlpatterns = [
    # 게시글
    path('articles/', views.article_list),
    path('articles/<int:pk>/', views.article_detail),
    
    # 상호작용
    path('articles/<int:pk>/like/', views.toggle_like),
    path('articles/<int:pk>/scrap/', views.toggle_scrap),
    
    # 댓글
    path('articles/<int:article_pk>/comments/', views.create_comment),
    path('comments/<int:pk>/', views.delete_comment),
]
