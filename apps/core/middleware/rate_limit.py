"""
Middleware для ограничения частоты запросов (Rate Limiting)
"""
from django.core.cache import cache
from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


class RateLimitMiddleware(MiddlewareMixin):
    """
    Middleware для ограничения частоты запросов.
    
    Настройки (в settings.py):
    RATE_LIMIT_ENABLED = True
    RATE_LIMIT_REQUESTS = 100  # количество запросов
    RATE_LIMIT_PERIOD = 60  # период в секундах
    RATE_LIMIT_WHITELIST = ['127.0.0.1', 'localhost']
    """
    
    def __init__(self, get_response):
        super().__init__(get_response)
        self.enabled = getattr(settings, 'RATE_LIMIT_ENABLED', False)
        self.max_requests = getattr(settings, 'RATE_LIMIT_REQUESTS', 100)
        self.period = getattr(settings, 'RATE_LIMIT_PERIOD', 60)
        self.whitelist = getattr(settings, 'RATE_LIMIT_WHITELIST', [])
    
    def process_request(self, request):
        """Проверка лимита запросов"""
        if not self.enabled:
            return None
        
        # Получение IP адреса
        ip_address = self.get_client_ip(request)
        
        # Пропускаем белый список
        if ip_address in self.whitelist:
            return None
        
        # Проверка только для API endpoints
        if not request.path.startswith('/api/'):
            return None
        
        # Ключ для кеша
        cache_key = f'rate_limit:{ip_address}'
        
        # Получение текущего количества запросов
        requests_count = cache.get(cache_key, 0)
        
        if requests_count >= self.max_requests:
            logger.warning(
                f"Rate limit exceeded for IP {ip_address}. "
                f"Requests: {requests_count}/{self.max_requests}"
            )
            
            return JsonResponse(
                {
                    'error': 'Too many requests',
                    'message': f'Rate limit exceeded. Try again later.',
                    'limit': self.max_requests,
                    'period': self.period
                },
                status=429
            )
        
        # Увеличиваем счетчик
        cache.set(cache_key, requests_count + 1, self.period)
        
        # Добавляем заголовки с информацией о лимите
        request._rate_limit_remaining = self.max_requests - requests_count - 1
        
        return None
    
    def process_response(self, request, response):
        """Добавление заголовков с информацией о лимите"""
        if self.enabled and hasattr(request, '_rate_limit_remaining'):
            response['X-RateLimit-Limit'] = str(self.max_requests)
            response['X-RateLimit-Remaining'] = str(request._rate_limit_remaining)
            response['X-RateLimit-Reset'] = str(self.period)
        
        return response
    
    @staticmethod
    def get_client_ip(request):
        """Получение IP адреса клиента"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
