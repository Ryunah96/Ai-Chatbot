import os
import django
import random
from datetime import datetime, timedelta

# Django 환경 설정
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pierce.settings')
django.setup()

from accounts.models import Student
from community.models import Article

def create_dummy_community_data():
    try:
        # 1. 더미 사용자 생성 (5명)
        dummy_users = []
        names = ['김싸피', '이알고', '박자바', '최파이', '정디비']
        
        print("Creating dummy users...")
        for i, name in enumerate(names):
            student, created = Student.objects.get_or_create(
                student_number=f"99999{i}",
                defaults={
                    'name': name,
                    'generation': 13,
                    'region': '서울',
                    'class_no': '1반',
                    'email': f"dummy{i}@ssafy.com",
                    'phone': f"010-0000-000{i}",
                    'join_date': '2025-01-01',
                    'expected_graduation': '2025-12-31',
                    'status': '재학',
                    'password': 'dummy_password'
                }
            )
            dummy_users.append(student)
        
        print(f"Created/Found {len(dummy_users)} dummy users.")

        # 2. 게시글 생성
        categories = ['free', 'info']  # models.py에서 확인한 카테고리
        titles = {
            'free': [
                "오늘 점심 뭐 나오나요?",
                "알고리즘 너무 어려워요 ㅠㅠ",
                "주말에 스터디 하실 분 구합니다",
                "서울 캠퍼스 근처 맛집 추천좀요",
                "다들 취업 준비 잘 되가시나요?"
            ],
            'info': [
                "[공지] 1학기 프로젝트 일정 안내",
                "SSAFY 수료생 취업 후기 공유",
                "알고리즘 스터디 자료 모음",
                "면접 대비 CS 기출문제",
                "해커톤 참가자 모집합니다"
            ]
        }
        
        contents = [
            "내용이 들어갑니다. 재미있는 싸피 생활!",
            "다들 파이팅합시다.",
            "질문이 있어서 글 남깁니다.",
            "자세한 내용은 첨부파일 확인 부탁드립니다.",
            "댓글로 정보 공유해요~"
        ]

        created_count = 0
        for category in categories:
            print(f"Creating articles for category: {category}")
            # 각 카테고리별로 5개씩 생성
            category_titles = titles.get(category, ["제목 없음"] * 5)
            
            for i in range(5):
                author = random.choice(dummy_users)
                title = category_titles[i] if i < len(category_titles) else f"{category} 게시글 {i+1}"
                content = random.choice(contents)
                
                Article.objects.create(
                    student=author,
                    category=category,
                    title=title,
                    content=content,
                    use_nickname=random.choice([True, False]),
                    views=random.randint(0, 100)
                )
                created_count += 1

        print(f"Successfully created {created_count} dummy articles across {len(categories)} categories.")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    create_dummy_community_data()
