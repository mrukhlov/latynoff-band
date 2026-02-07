"""
Management command для проверки готовности к deployment
"""
from django.core.management.base import BaseCommand
from django.conf import settings
from django.core.checks import run_checks, Error, Warning
from django.db import connection
from django.core.cache import cache
import sys


class Command(BaseCommand):
    help = 'Проверка готовности приложения к production deployment'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--strict',
            action='store_true',
            help='Строгий режим - ошибка при любом предупреждении',
        )
    
    def handle(self, *args, **options):
        """Выполнение проверок"""
        strict_mode = options['strict']
        has_errors = False
        has_warnings = False
        
        self.stdout.write(self.style.SUCCESS('=' * 70))
        self.stdout.write(self.style.SUCCESS('Проверка готовности к deployment'))
        self.stdout.write(self.style.SUCCESS('=' * 70))
        
        # 1. Проверка DEBUG режима
        self.stdout.write('\n1. Проверка DEBUG режима...')
        if settings.DEBUG:
            self.stdout.write(self.style.ERROR('   ✗ DEBUG=True в production недопустим!'))
            has_errors = True
        else:
            self.stdout.write(self.style.SUCCESS('   ✓ DEBUG=False'))
        
        # 2. Проверка SECRET_KEY
        self.stdout.write('\n2. Проверка SECRET_KEY...')
        if settings.SECRET_KEY == 'django-insecure-CHANGEME':
            self.stdout.write(self.style.ERROR('   ✗ SECRET_KEY не изменен!'))
            has_errors = True
        elif len(settings.SECRET_KEY) < 50:
            self.stdout.write(self.style.WARNING('   ! SECRET_KEY слишком короткий'))
            has_warnings = True
        else:
            self.stdout.write(self.style.SUCCESS('   ✓ SECRET_KEY настроен'))
        
        # 3. Проверка ALLOWED_HOSTS
        self.stdout.write('\n3. Проверка ALLOWED_HOSTS...')
        if not settings.ALLOWED_HOSTS or settings.ALLOWED_HOSTS == ['*']:
            self.stdout.write(self.style.ERROR('   ✗ ALLOWED_HOSTS не настроен правильно'))
            has_errors = True
        else:
            self.stdout.write(self.style.SUCCESS(f'   ✓ ALLOWED_HOSTS: {settings.ALLOWED_HOSTS}'))
        
        # 4. Проверка подключения к БД
        self.stdout.write('\n4. Проверка подключения к БД...')
        try:
            with connection.cursor() as cursor:
                cursor.execute('SELECT 1')
            self.stdout.write(self.style.SUCCESS('   ✓ Подключение к БД работает'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'   ✗ Ошибка подключения к БД: {e}'))
            has_errors = True
        
        # 5. Проверка кеша
        self.stdout.write('\n5. Проверка кеша...')
        try:
            cache.set('deployment_check', 'ok', 10)
            if cache.get('deployment_check') == 'ok':
                self.stdout.write(self.style.SUCCESS('   ✓ Кеш работает'))
            else:
                raise Exception('Cache value mismatch')
        except Exception as e:
            self.stdout.write(self.style.WARNING(f'   ! Кеш не работает: {e}'))
            has_warnings = True
        
        # 6. Проверка HTTPS настроек
        self.stdout.write('\n6. Проверка HTTPS настроек...')
        https_settings = {
            'SECURE_SSL_REDIRECT': getattr(settings, 'SECURE_SSL_REDIRECT', False),
            'SESSION_COOKIE_SECURE': getattr(settings, 'SESSION_COOKIE_SECURE', False),
            'CSRF_COOKIE_SECURE': getattr(settings, 'CSRF_COOKIE_SECURE', False),
            'SECURE_HSTS_SECONDS': getattr(settings, 'SECURE_HSTS_SECONDS', 0),
        }
        
        all_https_ok = all(https_settings.values())
        if all_https_ok:
            self.stdout.write(self.style.SUCCESS('   ✓ HTTPS настройки в порядке'))
        else:
            self.stdout.write(self.style.WARNING('   ! Некоторые HTTPS настройки отключены:'))
            for key, value in https_settings.items():
                if not value:
                    self.stdout.write(f'     - {key}: {value}')
            has_warnings = True
        
        # 7. Проверка статических файлов
        self.stdout.write('\n7. Проверка статических файлов...')
        if hasattr(settings, 'STATIC_ROOT') and settings.STATIC_ROOT:
            self.stdout.write(self.style.SUCCESS(f'   ✓ STATIC_ROOT: {settings.STATIC_ROOT}'))
        else:
            self.stdout.write(self.style.WARNING('   ! STATIC_ROOT не настроен'))
            has_warnings = True
        
        # 8. Django system checks
        self.stdout.write('\n8. Django system checks...')
        issues = run_checks()
        if issues:
            for issue in issues:
                if isinstance(issue, Error):
                    self.stdout.write(self.style.ERROR(f'   ✗ {issue}'))
                    has_errors = True
                elif isinstance(issue, Warning):
                    self.stdout.write(self.style.WARNING(f'   ! {issue}'))
                    has_warnings = True
        else:
            self.stdout.write(self.style.SUCCESS('   ✓ Все проверки пройдены'))
        
        # Итоги
        self.stdout.write('\n' + '=' * 70)
        if has_errors:
            self.stdout.write(self.style.ERROR('РЕЗУЛЬТАТ: ОБНАРУЖЕНЫ КРИТИЧЕСКИЕ ОШИБКИ'))
            self.stdout.write(self.style.ERROR('Deployment НЕ рекомендуется!'))
            sys.exit(1)
        elif has_warnings:
            if strict_mode:
                self.stdout.write(self.style.ERROR('РЕЗУЛЬТАТ: ОБНАРУЖЕНЫ ПРЕДУПРЕЖДЕНИЯ (strict mode)'))
                sys.exit(1)
            else:
                self.stdout.write(self.style.WARNING('РЕЗУЛЬТАТ: Есть предупреждения, но можно продолжить'))
                self.stdout.write(self.style.SUCCESS('Deployment разрешен с оговорками'))
        else:
            self.stdout.write(self.style.SUCCESS('РЕЗУЛЬТАТ: ВСЕ ПРОВЕРКИ ПРОЙДЕНЫ'))
            self.stdout.write(self.style.SUCCESS('Приложение готово к deployment!'))
        
        self.stdout.write('=' * 70 + '\n')
