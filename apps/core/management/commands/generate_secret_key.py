"""
Management command для генерации SECRET_KEY
"""
from django.core.management.base import BaseCommand
from django.core.management.utils import get_random_secret_key


class Command(BaseCommand):
    help = 'Генерация нового SECRET_KEY для Django'
    
    def handle(self, *args, **options):
        """Генерация и вывод нового SECRET_KEY"""
        secret_key = get_random_secret_key()
        
        self.stdout.write(self.style.SUCCESS('Новый SECRET_KEY сгенерирован:'))
        self.stdout.write('')
        self.stdout.write(secret_key)
        self.stdout.write('')
        self.stdout.write(self.style.WARNING('Добавьте его в .env файл:'))
        self.stdout.write(f'SECRET_KEY={secret_key}')
        self.stdout.write('')
        self.stdout.write(self.style.WARNING('ВАЖНО: Храните SECRET_KEY в секрете!'))
