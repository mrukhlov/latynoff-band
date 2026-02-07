"""
Middleware для дополнительной безопасности
"""
from django.utils.deprecation import MiddlewareMixin
import logging

logger = logging.getLogger(__name__)


class SecurityHeadersMiddleware(MiddlewareMixin):
    """
    Middleware для добавления дополнительных заголовков безопасности.
    """
    
    def process_response(self, request, response):
        """Добавление security headers"""
        
        # Content Security Policy
        response['Content-Security-Policy'] = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' 'unsafe-eval' https://cdn.jsdelivr.net; "
            "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
            "img-src 'self' data: https:; "
            "font-src 'self' data: https://cdn.jsdelivr.net; "
            "connect-src 'self'; "
            "frame-ancestors 'none';"
        )
        
        # Permissions Policy (замена Feature-Policy)
        response['Permissions-Policy'] = (
            "geolocation=(), "
            "microphone=(), "
            "camera=()"
        )
        
        # Referrer Policy
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        # X-Content-Type-Options (уже есть в Django, но для уверенности)
        response['X-Content-Type-Options'] = 'nosniff'
        
        # X-Frame-Options (уже есть в Django)
        if 'X-Frame-Options' not in response:
            response['X-Frame-Options'] = 'DENY'
        
        return response


class RequestLoggingMiddleware(MiddlewareMixin):
    """
    Middleware для логирования подозрительных запросов.
    """
    
    SUSPICIOUS_PATTERNS = [
        '../', '..',  # Path traversal
        '<script', '</script>',  # XSS attempts
        'union select', 'drop table',  # SQL injection
        '<?php', '<?xml',  # Code injection
    ]
    
    def process_request(self, request):
        """Проверка запроса на подозрительные паттерны"""
        
        # Проверка query string
        query_string = request.META.get('QUERY_STRING', '').lower()
        for pattern in self.SUSPICIOUS_PATTERNS:
            if pattern in query_string:
                logger.warning(
                    f"Suspicious request detected from {self.get_client_ip(request)}: "
                    f"{request.method} {request.path} - Pattern: {pattern}"
                )
                break
        
        # Проверка POST данных
        if request.method == 'POST':
            try:
                post_data = str(request.POST).lower()
                for pattern in self.SUSPICIOUS_PATTERNS:
                    if pattern in post_data:
                        logger.warning(
                            f"Suspicious POST data from {self.get_client_ip(request)}: "
                            f"Pattern: {pattern}"
                        )
                        break
            except Exception:
                pass
        
        return None
    
    @staticmethod
    def get_client_ip(request):
        """Получение IP адреса клиента"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
