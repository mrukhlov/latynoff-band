"""
Management command для создания тестовых данных
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()


class Command(BaseCommand):
    help = 'Создание тестовых данных для разработки'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--users',
            type=int,
            default=10,
            help='Количество пользователей для создания',
        )
    
    def handle(self, *args, **options):
        """Создание тестовых данных"""
        num_users = options['users']
        
        self.stdout.write(self.style.SUCCESS(f'Создание {num_users} тестовых пользователей...'))
        
        # Создание суперпользователя (если не существует)
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@example.com',
                password='admin123'
            )
            self.stdout.write(self.style.SUCCESS('✓ Создан суперпользователь: admin / admin123'))
        
        # Создание обычных пользователей
        created_count = 0
        for i in range(1, num_users + 1):
            username = f'user{i}'
            if not User.objects.filter(username=username).exists():
                User.objects.create_user(
                    username=username,
                    email=f'user{i}@example.com',
                    password='password123'
                )
                created_count += 1
        
        self.stdout.write(self.style.SUCCESS(f'✓ Создано {created_count} пользователей'))
        self.stdout.write('')
        self.stdout.write('Тестовые данные созданы успешно!')
