import os
import django
import random
from datetime import datetime, timedelta

# Django 환경 설정
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pierce.settings')
django.setup()

from accounts.models import Student
from community.models import Article

def create_best_hot_articles():
    try:
        dummy_users = Student.objects.all()
        if not dummy_users:
            print("No users found. Run create_dummy_community.py first.")
            return

        # ==========================================
        # 1. Hot 게시판용 글 생성 (24시간 이내 + 좋아요 10개 이상)
        # ==========================================
        print("Creating Hot Articles...")
        hot_titles = [
            "🔥 이번 주말 연합 해커톤 모집합니다!",
            "코테 합격 비법 공유합니다 (필독)",
            "싸피 1학기 우수 프로젝트 선정작"
        ]
        
        for title in hot_titles:
            article = Article.objects.create(
                student=random.choice(dummy_users),
                category='info',
                title=title,
                content="이 글은 Hot 게시판에 가기 위해 생성되었습니다.\n" * 5,
                use_nickname=False,
                views=random.randint(100, 500)
            )
            # 24시간 이내 생성 (기본값이지만 명시적 확인)
            # 좋아요 12~20개 추가
            for _ in range(random.randint(12, 20)):
                user = random.choice(dummy_users)
                article.like_users.add(user) # 중복 허용 (ManyToManyField .add는 중복 무시하지만 여기선 user pool이 작아서 중복될 수 있음. 실제론 count만 중요)
        
        # ==========================================
        # 2. Best 게시판용 글 생성 (좋아요 50개 이상)
        # ==========================================
        print("Creating Best Articles...")
        best_titles = [
            "🏆 [전설의 글] 싸피가 내 인생을 바꿨다",
            "개발자 필독서 Top 10 정리",
            "삼성전자 최종 합격 수기"
        ]
        
        # 좋아요 50개를 채우려면 유저가 더 필요할 수 있음. 
        # 유저 수가 부족하면 중복 like가 안되므로, 유저를 더 만들거나 like_users.count() 로직을 우회할 수 없으므로 유저를 추가 생성해야 함.
        # 하지만 models.py의 like_users는 M2M 필드임.
        # User count check
        current_users_count = dummy_users.count()
        needed_likes = 50
        
        if current_users_count < needed_likes:
            print(f"Not enough users ({current_users_count}) for Best article (need 50). Creating more dummy users...")
            more_users = []
            for i in range(current_users_count, needed_likes + 5):
                s, _ = Student.objects.get_or_create(
                    student_number=f"88888{i}",
                    defaults={
                        'name': f"BestMaker{i}",
                        'generation': 13,
                        'region': '서울',
                        'class_no': '2반',
                        'email': f"best{i}@ssafy.com",
                        'phone': f"010-9999-{i:04d}",
                        'join_date': '2025-01-01',
                        'expected_graduation': '2025-12-31',
                        'status': '재학',
                        'password': 'dummy'
                    }
                )
                more_users.append(s)
            dummy_users = list(dummy_users) + more_users
            
        for title in best_titles:
            article = Article.objects.create(
                student=random.choice(dummy_users),
                category='free',
                title=title,
                content="이 글은 Best 게시판에 가기 위해 생성되었습니다.\n" * 10,
                use_nickname=True,
                views=random.randint(1000, 5000)
            )
            # 좋아요 55~60개 추가
            # set으로 중복 제거하며 random picking
            likers = random.sample(list(dummy_users), k=random.randint(50, min(55, len(dummy_users))))
            article.like_users.add(*likers)

        print("Successfully created Best/Hot articles.")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    create_best_hot_articles()
