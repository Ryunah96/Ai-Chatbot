import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth import get_user_model
from community.models import Article, Comment
from academics.models import Attendance, Evaluation, AlgorithmRecord, Schedule

User = get_user_model()

class Command(BaseCommand):
    help = 'Seeds the database with test data including Hot and Best articles.'

    def handle(self, *args, **options):
        self.stdout.write('Starting data seeding...')

        # 1. Ensure we have at least one real user (or use the first one found)
        real_users = User.objects.filter(username__startswith='test').exclude(username__startswith='ghost_')
        if not real_users.exists():
            real_users = User.objects.exclude(username__startswith='ghost_')
        
        if not real_users.exists():
            self.stdout.write(self.style.ERROR('No users found! Please create at least one user manually first.'))
            return

        target_user = real_users.first()
        self.stdout.write(f'Using user "{target_user.username}" as the author of main posts.')

        # 2. Create "Ghost" users for likes (Need 50+ for Best)
        self.stdout.write('Creating/Checking Ghost users for likes...')
        ghosts = []
        needed_ghosts = 55
        current_ghosts = User.objects.filter(username__startswith='ghost_').count()
        
        for i in range(current_ghosts, needed_ghosts):
            ghost = User.objects.create_user(
                username=f'ghost_{i+1}',
                password='password123',
                nickname=f'Ghost {i+1}',
                name=f'Ghost User {i+1}'
            )
            ghosts.append(ghost)
        
        all_ghosts = list(User.objects.filter(username__startswith='ghost_'))
        self.stdout.write(f'Ready with {len(all_ghosts)} ghost users.')

        # 3. Create "Hot" Article (Recent + 15 Likes)
        hot_article = Article.objects.create(
            student=target_user,
            title='[HOT] This is a Hot Topic Article',
            content='This article is created by the seed script. It should appear in the HOT section immediately because it has sufficient likes and is recent.',
            category='free',
            created_at=timezone.now() - timedelta(hours=2)
        )
        # Add likes
        for ghost in all_ghosts[:15]: # 15 likes
            hot_article.like_users.add(ghost)
        self.stdout.write(self.style.SUCCESS(f'Created HOT article: "{hot_article.title}"'))

        # 4. Create "Best" Article (55 Likes)
        best_article = Article.objects.create(
            student=target_user,
            title='[BEST] All Time Legend Article',
            content='This article has over 50 likes from ghost users. It should appear in the BEST section.',
            category='info',
            created_at=timezone.now() - timedelta(days=3)
        )
        for ghost in all_ghosts[:52]: # 52 likes
            best_article.like_users.add(ghost)
        self.stdout.write(self.style.SUCCESS(f'Created BEST article: "{best_article.title}"'))

        # 5. Create Normal Articles
        for i in range(5):
            Article.objects.create(
                student=target_user,
                title=f'Normal Daily Post {i+1}',
                content=f'Just a normal post content {i+1}.',
                category=random.choice(['free', 'info'])
            )
        self.stdout.write(f'Created 5 normal articles.')

        # 6. Add some Academics Data (Optional polish)
        if not Attendance.objects.filter(student=target_user).exists():
            Attendance.objects.create(student=target_user, date=timezone.now().date(), status='출석')
            self.stdout.write('Added today attendance.')

        self.stdout.write(self.style.SUCCESS('Data seeding completed successfully!'))
