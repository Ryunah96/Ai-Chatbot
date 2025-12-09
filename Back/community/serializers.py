from rest_framework import serializers
from .models import Article, Comment
from accounts.serializers import StudentSerializer

class CommentSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()
    is_author = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = ['id', 'article', 'student', 'student_name', 'content', 'created_at', 'updated_at', 'is_author', 'use_nickname']
        read_only_fields = ['student']

    def get_student_name(self, obj):
        if obj.use_nickname and obj.student.nickname:
            return obj.student.nickname
        return obj.student.name

    def get_is_author(self, obj):
        request = self.context.get('request')
        if request and request.user:
            return obj.student == request.user
        return False

class ArticleListSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()
    like_count = serializers.IntegerField(source='like_users.count', read_only=True)
    comment_count = serializers.IntegerField(source='comments.count', read_only=True)
    
    class Meta:
        model = Article
        fields = ['id', 'category', 'title', 'student_name', 'views', 'like_count', 'comment_count', 'created_at']

    def get_student_name(self, obj):
        if obj.use_nickname and obj.student.nickname:
            return obj.student.nickname
        return obj.student.name

class ArticleDetailSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()
    comments = CommentSerializer(many=True, read_only=True)
    like_count = serializers.IntegerField(source='like_users.count', read_only=True)
    scrap_count = serializers.IntegerField(source='scrap_users.count', read_only=True)
    is_liked = serializers.SerializerMethodField()
    is_scrapped = serializers.SerializerMethodField()
    is_author = serializers.SerializerMethodField()

    class Meta:
        model = Article
        fields = '__all__'
        read_only_fields = ['student', 'views', 'like_users', 'scrap_users']

    def get_student_name(self, obj):
        if obj.use_nickname and obj.student.nickname:
            return obj.student.nickname
        return obj.student.name

    def get_is_liked(self, obj):
        request = self.context.get('request')
        if request and request.user:
            return obj.like_users.filter(pk=request.user.pk).exists()
        return False

    def get_is_scrapped(self, obj):
        request = self.context.get('request')
        if request and request.user:
            return obj.scrap_users.filter(pk=request.user.pk).exists()
        return False
        
    def get_is_author(self, obj):
        request = self.context.get('request')
        if request and request.user:
            return obj.student == request.user
        return False
