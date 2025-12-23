import os
import django
import random
from datetime import datetime, timedelta

# Django 환경 설정
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pierce.settings')
django.setup()

from accounts.models import Student
from academics.models import AlgorithmRecord

def create_dummy_data():
    try:
        # 사용자 찾기
        student = Student.objects.get(name='유동연')
        print(f"User found: {student.name}")
        
        platforms = ['BOJ', 'SWEA', 'Programmers']
        difficulties = ['D1', 'D2', 'D3', 'D4', 'Gold 5', 'Gold 4', 'Silver 1', 'Silver 2']
        languages = ['Python', 'Java', 'C++', 'JavaScript']
        
        # 더미 데이터 생성
        records = []
        for i in range(15):
            record = AlgorithmRecord(
                student=student,
                problem_title=f"Time Complexity Problem {i+1000}",
                platform=random.choice(platforms),
                language=random.choice(languages),
                difficulty=random.choice(difficulties),
                code=f"def solution():\n    print('Hello World {i}')\n    return {i}",
                uploaded_at=datetime.now() - timedelta(days=random.randint(0, 365))
            )
            records.append(record)
        
        AlgorithmRecord.objects.bulk_create(records)
        print(f"Successfully created {len(records)} dummy records for {student.name}")
        
    except Student.DoesNotExist:
        print("Error: Student '유동연' not found.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    create_dummy_data()
