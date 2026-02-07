"""
Общие views для приложения
"""
from django.http import JsonResponse
from django.db import connection
from django.core.cache import cache
from django.conf import settings
import time
import logging

logger = logging.getLogger(__name__)


def health_check(request):
    """
    Health check endpoint для мониторинга состояния приложения.
    
    Проверяет:
    - Доступность базы данных
    - Доступность Redis/Cache
    - Общее состояние приложения
    
    Returns:
        JsonResponse: Статус здоровья приложения
    """
    health_status = {
        'status': 'healthy',
        'timestamp': time.time(),
        'checks': {}
    }
    
    # Проверка базы данных
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT 1')
            cursor.fetchone()
        health_status['checks']['database'] = {
            'status': 'ok',
            'message': 'Database connection is healthy'
        }
    except Exception as e:
        logger.error(f"Database health check failed: {str(e)}")
        health_status['status'] = 'unhealthy'
        health_status['checks']['database'] = {
            'status': 'error',
            'message': f'Database connection failed: {str(e)}'
        }
    
    # Проверка Redis/Cache
    try:
        cache_key = 'health_check_test'
        cache.set(cache_key, 'ok', 10)
        cached_value = cache.get(cache_key)
        
        if cached_value == 'ok':
            health_status['checks']['cache'] = {
                'status': 'ok',
                'message': 'Cache is healthy'
            }
        else:
            raise Exception('Cache value mismatch')
    except Exception as e:
        logger.error(f"Cache health check failed: {str(e)}")
        health_status['status'] = 'unhealthy'
        health_status['checks']['cache'] = {
            'status': 'error',
            'message': f'Cache connection failed: {str(e)}'
        }
    
    # Дополнительная информация в режиме отладки
    if settings.DEBUG:
        health_status['debug_info'] = {
            'django_version': settings.DJANGO_VERSION if hasattr(settings, 'DJANGO_VERSION') else 'unknown',
            'debug_mode': settings.DEBUG,
            'allowed_hosts': settings.ALLOWED_HOSTS,
        }
    
    status_code = 200 if health_status['status'] == 'healthy' else 503
    return JsonResponse(health_status, status=status_code)


def readiness_check(request):
    """
    Readiness check для Kubernetes/Docker Swarm.
    Показывает, готово ли приложение принимать трафик.
    """
    # Более простая проверка - только база данных
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT 1')
        return JsonResponse({'status': 'ready'}, status=200)
    except Exception as e:
        logger.error(f"Readiness check failed: {str(e)}")
        return JsonResponse({'status': 'not ready', 'error': str(e)}, status=503)


def liveness_check(request):
    """
    Liveness check для Kubernetes.
    Показывает, жив ли процесс приложения.
    """
    return JsonResponse({'status': 'alive'}, status=200)
