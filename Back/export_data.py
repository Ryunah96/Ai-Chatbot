import os
import django
import json
from django.core import serializers

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pierce.settings')
django.setup()

from accounts.models import Student
from academics.models import Attendance, Evaluation, AlgorithmRecord, Schedule
from community.models import Article, Comment
# ChatHistory는 제외 (필수 아님)

def export_all_data():
    data = []
    
    # 순서대로 serialization (Foreign Key 의존성 고려: Student -> Others)
    
    # 1. Accounts
    students = Student.objects.all()
    print(f"Exporting {students.count()} Students...")
    data.extend(json.loads(serializers.serialize('json', students)))
    
    # 2. Academics
    attendances = Attendance.objects.all()
    print(f"Exporting {attendances.count()} Attendances...")
    data.extend(json.loads(serializers.serialize('json', attendances)))
    
    evals = Evaluation.objects.all()
    print(f"Exporting {evals.count()} Evaluations...")
    data.extend(json.loads(serializers.serialize('json', evals)))
    
    algos = AlgorithmRecord.objects.all()
    print(f"Exporting {algos.count()} AlgorithmRecords...")
    data.extend(json.loads(serializers.serialize('json', algos)))
    
    schedules = Schedule.objects.all()
    print(f"Exporting {schedules.count()} Schedules...")
    data.extend(json.loads(serializers.serialize('json', schedules)))
    
    # 3. Community
    articles = Article.objects.all()
    print(f"Exporting {articles.count()} Articles...")
    data.extend(json.loads(serializers.serialize('json', articles)))
    
    comments = Comment.objects.all()
    print(f"Exporting {comments.count()} Comments...")
    data.extend(json.loads(serializers.serialize('json', comments)))

    # 파일 저장
    output_file = 'final_data_dump.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
        
    print(f"Successfully exported all data to {output_file}")

if __name__ == '__main__':
    export_all_data()
