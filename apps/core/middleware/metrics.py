"""
Middleware для сбора метрик производительности
"""
import time
import logging
from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger(__name__)

try:
    from prometheus_client import Counter, Histogram, Gauge
    
    REQUEST_COUNT = Counter(
        'http_requests_total',
        'Total HTTP requests',
        ['method', 'endpoint', 'status']
    )
    
    REQUEST_DURATION = Histogram(
        'http_request_duration_seconds',
        'HTTP request duration in seconds',
        ['method', 'endpoint']
    )
    
    ACTIVE_REQUESTS = Gauge(
        'http_requests_active',
        'Number of active HTTP requests'
    )
    
    PROMETHEUS_AVAILABLE = True
except ImportError:
    PROMETHEUS_AVAILABLE = False
    logger.warning("Prometheus client not installed. Metrics collection disabled.")


class MetricsMiddleware(MiddlewareMixin):
    """
    Middleware для сбора метрик HTTP запросов.
    
    Собирает:
    - Количество запросов по методам и статусам
    - Длительность обработки запросов
    - Количество активных запросов
    """
    
    def process_request(self, request):
        """Начало обработки запроса"""
        request._start_time = time.time()
        
        if PROMETHEUS_AVAILABLE:
            ACTIVE_REQUESTS.inc()
        
        return None
    
    def process_response(self, request, response):
        """Завершение обработки запроса"""
        if hasattr(request, '_start_time'):
            duration = time.time() - request._start_time
            
            # Логирование медленных запросов
            if duration > 1.0:  # Больше 1 секунды
                logger.warning(
                    f"Slow request: {request.method} {request.path} "
                    f"took {duration:.2f}s"
                )
            
            if PROMETHEUS_AVAILABLE:
                ACTIVE_REQUESTS.dec()
                
                REQUEST_COUNT.labels(
                    method=request.method,
                    endpoint=request.path,
                    status=response.status_code
                ).inc()
                
                REQUEST_DURATION.labels(
                    method=request.method,
                    endpoint=request.path
                ).observe(duration)
        
        return response
    
    def process_exception(self, request, exception):
        """Обработка исключений"""
        if PROMETHEUS_AVAILABLE and hasattr(request, '_start_time'):
            ACTIVE_REQUESTS.dec()
        
        logger.error(
            f"Exception in {request.method} {request.path}: {str(exception)}",
            exc_info=True
        )
        
        return None
