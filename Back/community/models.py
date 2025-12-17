from django.db import models
from django.conf import settings

class Article(models.Model):
    CATEGORY_CHOICES = [
        ('free', '자유게시판'),
        ('info', '정보게시판'),
    ]

    student = models.ForeignKey('accounts.Student', on_delete=models.CASCADE, related_name='articles')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='free')
    title = models.CharField(max_length=200)
    content = models.TextField()
    image = models.ImageField(upload_to='articles/', blank=True, null=True)
    
    # 조회수
    views = models.IntegerField(default=0)
    
    # 시간 정보
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # 상호작용 (좋아요, 스크랩)
    like_users = models.ManyToManyField('accounts.Student', related_name='like_articles', blank=True)
    scrap_users = models.ManyToManyField('accounts.Student', related_name='scrap_articles', blank=True)
    
    # 닉네임 사용 여부
    use_nickname = models.BooleanField(default=False)

    def __str__(self):
        return f"[{self.get_category_display()}] {self.title}"

class Comment(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='comments')
    student = models.ForeignKey('accounts.Student', on_delete=models.CASCADE, related_name='comments')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    use_nickname = models.BooleanField(default=False)

    def __str__(self):
        return f"Comment by {self.student.name} on {self.article.title}"
