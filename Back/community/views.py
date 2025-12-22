from rest_framework import status
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from datetime import timedelta
from .models import Article, Comment
from .serializers import ArticleListSerializer, ArticleDetailSerializer, CommentSerializer

# ================================
# 게시글 목록 및 생성 (List & Create)
# ================================

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def article_list(request):
    if request.method == 'GET':
        category = request.query_params.get('category')
        filter_type = request.query_params.get('filter') # my, commented, scrap, hot, best
        
        articles = Article.objects.all().annotate(
            like_count=Count('like_users'),
            comment_count=Count('comments')
        ).order_by('-created_at')

        # 필터링
        if category:
            articles = articles.filter(category=category)
            
        if filter_type == 'my':
            articles = articles.filter(student=request.user)
        elif filter_type == 'commented':
            articles = articles.filter(comments__student=request.user).distinct()
        elif filter_type == 'scrap':
            articles = articles.filter(scrap_users=request.user)
        elif filter_type == 'hot':
            # Hot 게시판: 24시간 이내 작성 + 좋아요 10개 이상
            time_threshold = timezone.now() - timedelta(hours=24)
            articles = articles.filter(
                created_at__gte=time_threshold,
                like_count__gte=10
            )
        elif filter_type == 'best':
            # Best 게시판: 좋아요 50개 이상 (시간 무관)
            articles = articles.filter(like_count__gte=50)

        serializer = ArticleListSerializer(articles, many=True, context={'request': request})
        return Response(serializer.data)

    elif request.method == 'POST':
        serializer = ArticleDetailSerializer(data=request.data, context={'request': request})
        if serializer.is_valid(raise_exception=True):
            serializer.save(student=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)

# ================================
# 게시글 상세, 수정, 삭제 (Detail)
# ================================

@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def article_detail(request, pk):
    article = get_object_or_404(Article, pk=pk)

    if request.method == 'GET':
        # 조회수 증가 (쿠키 이용 등을 생략하고 단순 증가)
        article.views += 1
        article.save()
        serializer = ArticleDetailSerializer(article, context={'request': request})
        return Response(serializer.data)

    # 작성자 본인만 수정/삭제 가능
    if article.student != request.user:
        return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)

    if request.method == 'PUT':
        serializer = ArticleDetailSerializer(article, data=request.data, partial=True, context={'request': request})
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response(serializer.data)

    elif request.method == 'DELETE':
        article.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

# ================================
# 좋아요 / 스크랩 (Interact)
# ================================

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_like(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if article.like_users.filter(pk=request.user.pk).exists():
        article.like_users.remove(request.user)
        liked = False
    else:
        article.like_users.add(request.user)
        liked = True
    return Response({'liked': liked, 'count': article.like_users.count()})

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_scrap(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if article.scrap_users.filter(pk=request.user.pk).exists():
        article.scrap_users.remove(request.user)
        scrapped = False
    else:
        article.scrap_users.add(request.user)
        scrapped = True
    return Response({'scrapped': scrapped, 'count': article.scrap_users.count()})

# ================================
# 댓글 (Comments)
# ================================

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_comment(request, article_pk):
    article = get_object_or_404(Article, pk=article_pk)
    serializer = CommentSerializer(data=request.data, context={'request': request})
    if serializer.is_valid(raise_exception=True):
        serializer.save(article=article, student=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

@api_view(['PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def comment_detail(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    
    # 작성자 확인
    if comment.student != request.user:
        return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)

    if request.method == 'PUT':
        serializer = CommentSerializer(comment, data=request.data, partial=True, context={'request': request})
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response(serializer.data)

    elif request.method == 'DELETE':
        comment.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
