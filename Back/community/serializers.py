from rest_framework import serializers
from .models import Article, Comment
from accounts.serializers import StudentSerializer

class CommentSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()
    is_author = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = ['id', 'article', 'student', 'student_name', 'content', 'created_at', 'updated_at', 'is_author', 'use_nickname']
        read_only_fields = ['article', 'student']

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
    image = serializers.SerializerMethodField()
    like_count = serializers.IntegerField(source='like_users.count', read_only=True)
    comment_count = serializers.IntegerField(source='comments.count', read_only=True)
    scrap_count = serializers.IntegerField(source='scrap_users.count', read_only=True)
    
    class Meta:
        model = Article
        fields = ['id', 'category', 'title', 'content', 'image', 'student_name', 'views', 'like_count', 'comment_count', 'scrap_count', 'created_at']

    def get_student_name(self, obj):
        if obj.use_nickname and obj.student.nickname:
            return obj.student.nickname
        return obj.student.name
    
    def get_image(self, obj):
        if obj.image:
            from easy_thumbnails.files import get_thumbnailer
            request = self.context.get('request')
            try:
                # Generate thumbnail (100x100)
                thumbnail = get_thumbnailer(obj.image)['thumbnail']
                if request:
                    return request.build_absolute_uri(thumbnail.url)
                return thumbnail.url
            except Exception:
                # Fallback to original image if thumbnail generation fails
                if request:
                    return request.build_absolute_uri(obj.image.url)
                return obj.image.url
        return None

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
    
    def to_representation(self, instance):
        """Override to convert image to absolute URL in response"""
        representation = super().to_representation(instance)
        if instance.image:
            request = self.context.get('request')
            if request:
                representation['image'] = request.build_absolute_uri(instance.image.url)
            else:
                representation['image'] = instance.image.url
        return representation
