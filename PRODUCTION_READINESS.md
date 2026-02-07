# Руководство по подготовке приложения к production

## 📋 Содержание

1. [Архитектура и масштабирование](#архитектура-и-масштабирование)
2. [Безопасность](#безопасность)
3. [База данных](#база-данных)
4. [Кеширование](#кеширование)
5. [Тестирование](#тестирование)
6. [CI/CD](#cicd)
7. [Мониторинг и логирование](#мониторинг-и-логирование)
8. [Производительность](#производительность)
9. [Командная разработка](#командная-разработка)
10. [Документация](#документация)
11. [Инфраструктура](#инфраструктура)

---

## 🏗️ Архитектура и масштабирование

### Принципы проектирования

#### 1. **Разделение ответственности (Separation of Concerns)**
```
project/
├── apps/                  # Приложения Django
│   ├── users/            # Модуль пользователей
│   ├── api/              # API эндпоинты
│   └── core/             # Общая бизнес-логика
├── config/               # Конфигурация
├── services/             # Бизнес-логика
├── repositories/         # Работа с данными
└── utils/                # Утилиты
```

#### 2. **12-Factor App Methodology**
- **Codebase**: Один репозиторий, отслеживаемый в системе контроля версий
- **Dependencies**: Явное объявление зависимостей
- **Config**: Конфигурация в переменных окружения
- **Backing Services**: Сервисы как подключаемые ресурсы
- **Build, Release, Run**: Строгое разделение этапов
- **Processes**: Stateless процессы
- **Port Binding**: Самодостаточный сервис
- **Concurrency**: Масштабирование через процессы
- **Disposability**: Быстрый запуск и graceful shutdown
- **Dev/Prod Parity**: Минимизация различий между окружениями
- **Logs**: Логи как поток событий
- **Admin Processes**: Управляющие задачи как одноразовые процессы

#### 3. **Микросервисная архитектура (для крупных проектов)**
```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   API       │────▶│   Auth      │     │   Payment   │
│   Gateway   │     │   Service   │     │   Service   │
└─────────────┘     └─────────────┘     └─────────────┘
       │                    │                    │
       └────────────────────┴────────────────────┘
                            │
                    ┌───────▼───────┐
                    │   Message     │
                    │   Queue       │
                    │   (RabbitMQ)  │
                    └───────────────┘
```

### Горизонтальное масштабирование

#### Load Balancer конфигурация
```nginx
# nginx.conf
upstream django_app {
    least_conn;
    server web1:8000 weight=10 max_fails=3 fail_timeout=30s;
    server web2:8000 weight=10 max_fails=3 fail_timeout=30s;
    server web3:8000 weight=5 max_fails=3 fail_timeout=30s;
    
    keepalive 32;
}

server {
    listen 80;
    server_name example.com;
    
    location / {
        proxy_pass http://django_app;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Health check
        proxy_next_upstream error timeout http_502 http_503 http_504;
    }
}
```

---

## 🔒 Безопасность

### Django Security Settings

```python
# config/settings_prod.py

# HTTPS
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000  # 1 год
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# Security Headers
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_BROWSER_XSS_FILTER = True
X_FRAME_OPTIONS = 'DENY'

# CSRF
CSRF_COOKIE_HTTPONLY = True
CSRF_USE_SESSIONS = True
CSRF_COOKIE_SAMESITE = 'Strict'

# Session
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Strict'
SESSION_COOKIE_AGE = 3600  # 1 час

# Allowed Hosts
ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', '').split(',')

# Secret Key
SECRET_KEY = os.environ.get('SECRET_KEY')
if not SECRET_KEY:
    raise ImproperlyConfigured('SECRET_KEY must be set')

# Database credentials
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('DB_NAME'),
        'USER': os.environ.get('DB_USER'),
        'PASSWORD': os.environ.get('DB_PASSWORD'),
        'HOST': os.environ.get('DB_HOST'),
        'PORT': os.environ.get('DB_PORT', '5432'),
        'CONN_MAX_AGE': 600,
        'OPTIONS': {
            'sslmode': 'require',
        },
    }
}
```

### Контрольный список безопасности

- [ ] **Секреты в переменных окружения**, не в коде
- [ ] **Rate Limiting** для API
- [ ] **CORS** правильно настроен
- [ ] **SQL Injection защита** (использовать ORM)
- [ ] **XSS защита** (автоэкранирование в шаблонах)
- [ ] **CSRF токены** на всех формах
- [ ] **Валидация входных данных**
- [ ] **Аутентификация и авторизация**
- [ ] **Регулярные обновления зависимостей**
- [ ] **Security Headers** (Content Security Policy, etc.)
- [ ] **Логирование попыток несанкционированного доступа**
- [ ] **Двухфакторная аутентификация** (для критичных операций)

### Управление секретами

```python
# services/secrets_manager.py
import os
from typing import Optional

class SecretsManager:
    """Централизованное управление секретами"""
    
    @staticmethod
    def get_secret(key: str, default: Optional[str] = None) -> str:
        """Получить секрет из переменных окружения"""
        value = os.environ.get(key, default)
        if value is None:
            raise ValueError(f"Secret {key} not found")
        return value
    
    @staticmethod
    def get_database_url() -> str:
        """Получить URL базы данных"""
        return SecretsManager.get_secret('DATABASE_URL')
    
    @staticmethod
    def get_redis_url() -> str:
        """Получить URL Redis"""
        return SecretsManager.get_secret('REDIS_URL')
```

### Rate Limiting

```python
# middleware/rate_limit.py
from django.core.cache import cache
from django.http import HttpResponse
from typing import Callable

class RateLimitMiddleware:
    """Middleware для ограничения частоты запросов"""
    
    def __init__(self, get_response: Callable):
        self.get_response = get_response
    
    def __call__(self, request):
        if request.path.startswith('/api/'):
            ip = self.get_client_ip(request)
            cache_key = f'rate_limit:{ip}'
            
            requests_count = cache.get(cache_key, 0)
            if requests_count > 100:  # 100 запросов в минуту
                return HttpResponse('Too Many Requests', status=429)
            
            cache.set(cache_key, requests_count + 1, 60)
        
        return self.get_response(request)
    
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
```

---

## 🗄️ База данных

### Оптимизация запросов

```python
# Плохо: N+1 проблема
posts = Post.objects.all()
for post in posts:
    print(post.author.name)  # Запрос на каждой итерации

# Хорошо: select_related для ForeignKey
posts = Post.objects.select_related('author').all()
for post in posts:
    print(post.author.name)  # Один JOIN запрос

# Хорошо: prefetch_related для ManyToMany
posts = Post.objects.prefetch_related('tags').all()
for post in posts:
    print(post.tags.all())  # Два запроса вместо N+1
```

### Индексы

```python
# models.py
from django.db import models

class Article(models.Model):
    title = models.CharField(max_length=200, db_index=True)
    slug = models.SlugField(unique=True, db_index=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    status = models.CharField(max_length=20, db_index=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['status', 'created_at']),
            models.Index(fields=['author', 'status']),
        ]
        ordering = ['-created_at']
```

### Миграции

```python
# migrations/0002_add_index.py
from django.db import migrations, models

class Migration(migrations.Migration):
    
    dependencies = [
        ('articles', '0001_initial'),
    ]
    
    operations = [
        # Добавление индекса без блокировки таблицы (PostgreSQL)
        migrations.RunSQL(
            sql='CREATE INDEX CONCURRENTLY idx_article_status ON articles_article(status);',
            reverse_sql='DROP INDEX IF EXISTS idx_article_status;',
        ),
    ]
```

### Репликация и Sharding

```python
# config/settings_prod.py

DATABASE_ROUTERS = ['config.db_router.PrimaryReplicaRouter']

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('DB_NAME'),
        'USER': os.environ.get('DB_USER'),
        'PASSWORD': os.environ.get('DB_PASSWORD'),
        'HOST': os.environ.get('DB_PRIMARY_HOST'),
        'PORT': '5432',
    },
    'replica': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('DB_NAME'),
        'USER': os.environ.get('DB_USER'),
        'PASSWORD': os.environ.get('DB_PASSWORD'),
        'HOST': os.environ.get('DB_REPLICA_HOST'),
        'PORT': '5432',
    }
}

# config/db_router.py
class PrimaryReplicaRouter:
    """Роутер для разделения чтения и записи"""
    
    def db_for_read(self, model, **hints):
        """Чтение с реплики"""
        return 'replica'
    
    def db_for_write(self, model, **hints):
        """Запись в основную БД"""
        return 'default'
    
    def allow_relation(self, obj1, obj2, **hints):
        return True
    
    def allow_migrate(self, db, app_label, model_name=None, **hints):
        return db == 'default'
```

### Backup стратегия

```bash
#!/bin/bash
# scripts/backup_db.sh

BACKUP_DIR="/backups"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_FILE="$BACKUP_DIR/db_backup_$TIMESTAMP.sql.gz"

# Создание бэкапа
pg_dump -h $DB_HOST -U $DB_USER -d $DB_NAME | gzip > $BACKUP_FILE

# Загрузка в S3
aws s3 cp $BACKUP_FILE s3://my-backups/database/

# Удаление старых бэкапов (старше 30 дней)
find $BACKUP_DIR -name "db_backup_*.sql.gz" -mtime +30 -delete

# Проверка целостности
if [ $? -eq 0 ]; then
    echo "Backup successful: $BACKUP_FILE"
else
    echo "Backup failed!" | mail -s "Database Backup Failed" admin@example.com
fi
```

---

## ⚡ Кеширование

### Уровни кеширования

```python
# config/settings_prod.py

CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': os.environ.get('REDIS_URL'),
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
            'PARSER_CLASS': 'redis.connection.HiredisParser',
            'POOL_CLASS': 'redis.BlockingConnectionPool',
            'POOL_CLASS_KWARGS': {
                'max_connections': 50,
                'timeout': 20,
            },
            'CONNECTION_POOL_KWARGS': {
                'socket_connect_timeout': 5,
                'socket_timeout': 5,
            },
        },
        'KEY_PREFIX': 'myapp',
        'TIMEOUT': 300,
    },
    'sessions': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': os.environ.get('REDIS_SESSIONS_URL'),
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        },
        'KEY_PREFIX': 'session',
        'TIMEOUT': 3600,
    }
}

# Использовать Redis для сессий
SESSION_ENGINE = 'django.contrib.sessions.backends.cache'
SESSION_CACHE_ALIAS = 'sessions'
```

### Кеширование представлений

```python
# views.py
from django.views.decorators.cache import cache_page
from django.utils.decorators import method_decorator
from django.views.generic import ListView
from django.core.cache import cache

# Функциональные представления
@cache_page(60 * 15)  # 15 минут
def article_list(request):
    articles = Article.objects.all()
    return render(request, 'articles/list.html', {'articles': articles})

# Классовые представления
@method_decorator(cache_page(60 * 15), name='dispatch')
class ArticleListView(ListView):
    model = Article
    template_name = 'articles/list.html'

# Кеширование низкоуровневое
def get_popular_articles():
    cache_key = 'popular_articles'
    articles = cache.get(cache_key)
    
    if articles is None:
        articles = Article.objects.filter(
            views__gt=1000
        ).order_by('-views')[:10]
        cache.set(cache_key, articles, 60 * 60)  # 1 час
    
    return articles

# Инвалидация кеша
def invalidate_article_cache(article_id):
    cache_keys = [
        f'article:{article_id}',
        'popular_articles',
        'recent_articles',
    ]
    cache.delete_many(cache_keys)
```

### CDN для статики

```python
# config/settings_prod.py

# AWS S3 для статических файлов
AWS_ACCESS_KEY_ID = os.environ.get('AWS_ACCESS_KEY_ID')
AWS_SECRET_ACCESS_KEY = os.environ.get('AWS_SECRET_ACCESS_KEY')
AWS_STORAGE_BUCKET_NAME = os.environ.get('AWS_STORAGE_BUCKET_NAME')
AWS_S3_REGION_NAME = 'us-east-1'
AWS_S3_CUSTOM_DOMAIN = f'{AWS_STORAGE_BUCKET_NAME}.s3.amazonaws.com'

# CloudFront
CLOUDFRONT_DOMAIN = os.environ.get('CLOUDFRONT_DOMAIN')

STATIC_URL = f'https://{CLOUDFRONT_DOMAIN}/static/'
MEDIA_URL = f'https://{CLOUDFRONT_DOMAIN}/media/'

STATICFILES_STORAGE = 'storages.backends.s3boto3.S3Boto3Storage'
DEFAULT_FILE_STORAGE = 'storages.backends.s3boto3.S3Boto3Storage'
```

---

## 🧪 Тестирование

### Пирамида тестирования

```
       /\
      /  \      E2E Tests (5%)
     /────\
    /      \    Integration Tests (15%)
   /────────\
  /          \  Unit Tests (80%)
 /────────────\
```

### Unit тесты

```python
# tests/test_models.py
import pytest
from django.contrib.auth import get_user_model
from apps.articles.models import Article

User = get_user_model()

@pytest.mark.django_db
class TestArticleModel:
    
    def test_create_article(self):
        """Тест создания статьи"""
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com'
        )
        article = Article.objects.create(
            title='Test Article',
            content='Test content',
            author=user
        )
        
        assert article.title == 'Test Article'
        assert article.author == user
        assert article.slug == 'test-article'
    
    def test_article_str_representation(self):
        """Тест строкового представления"""
        user = User.objects.create_user(username='testuser')
        article = Article.objects.create(
            title='Test',
            author=user
        )
        
        assert str(article) == 'Test'
```

### Integration тесты

```python
# tests/test_views.py
import pytest
from django.urls import reverse
from django.test import Client

@pytest.mark.django_db
class TestArticleViews:
    
    def setup_method(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
    
    def test_article_list_view(self):
        """Тест списка статей"""
        # Создаем тестовые данные
        Article.objects.create(
            title='Article 1',
            author=self.user
        )
        Article.objects.create(
            title='Article 2',
            author=self.user
        )
        
        # Делаем запрос
        response = self.client.get(reverse('articles:list'))
        
        # Проверяем ответ
        assert response.status_code == 200
        assert len(response.context['articles']) == 2
    
    def test_create_article_requires_authentication(self):
        """Тест создания статьи без аутентификации"""
        response = self.client.post(
            reverse('articles:create'),
            {'title': 'Test', 'content': 'Content'}
        )
        
        assert response.status_code == 302  # Redirect to login
```

### API тесты

```python
# tests/test_api.py
import pytest
from rest_framework.test import APIClient
from rest_framework import status

@pytest.mark.django_db
class TestArticleAPI:
    
    def setup_method(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
    
    def test_list_articles(self):
        """Тест получения списка статей через API"""
        self.client.force_authenticate(user=self.user)
        
        response = self.client.get('/api/v1/articles/')
        
        assert response.status_code == status.HTTP_200_OK
        assert 'results' in response.data
    
    def test_create_article_via_api(self):
        """Тест создания статьи через API"""
        self.client.force_authenticate(user=self.user)
        
        data = {
            'title': 'Test Article',
            'content': 'Test content'
        }
        
        response = self.client.post('/api/v1/articles/', data)
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['title'] == 'Test Article'
```

### Фикстуры

```python
# conftest.py
import pytest
from django.contrib.auth import get_user_model

User = get_user_model()

@pytest.fixture
def user(db):
    """Создает тестового пользователя"""
    return User.objects.create_user(
        username='testuser',
        email='test@example.com',
        password='testpass123'
    )

@pytest.fixture
def admin_user(db):
    """Создает администратора"""
    return User.objects.create_superuser(
        username='admin',
        email='admin@example.com',
        password='adminpass123'
    )

@pytest.fixture
def api_client():
    """Создает API клиент"""
    from rest_framework.test import APIClient
    return APIClient()

@pytest.fixture
def authenticated_client(api_client, user):
    """Создает аутентифицированный клиент"""
    api_client.force_authenticate(user=user)
    return api_client
```

### Coverage

```bash
# pytest.ini
[pytest]
DJANGO_SETTINGS_MODULE = config.settings_test
python_files = tests.py test_*.py *_tests.py
addopts = 
    --cov=apps
    --cov-report=html
    --cov-report=term-missing
    --cov-fail-under=80
    --maxfail=1
    --tb=short
```

---

## 🔄 CI/CD

### GitHub Actions

```yaml
# .github/workflows/ci.yml
name: CI

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main, develop ]

jobs:
  test:
    runs-on: ubuntu-latest
    
    services:
      postgres:
        image: postgres:13
        env:
          POSTGRES_PASSWORD: postgres
          POSTGRES_DB: test_db
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
        ports:
          - 5432:5432
      
      redis:
        image: redis:6
        options: >-
          --health-cmd "redis-cli ping"
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
        ports:
          - 6379:6379
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: 3.9
    
    - name: Cache dependencies
      uses: actions/cache@v2
      with:
        path: ~/.cache/pip
        key: ${{ runner.os }}-pip-${{ hashFiles('**/requirements.txt') }}
        restore-keys: |
          ${{ runner.os }}-pip-
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install -r requirements-dev.txt
    
    - name: Run linters
      run: |
        flake8 .
        black --check .
        isort --check-only .
        mypy .
    
    - name: Run tests
      env:
        DATABASE_URL: postgresql://postgres:postgres@localhost:5432/test_db
        REDIS_URL: redis://localhost:6379/0
      run: |
        pytest --cov --cov-report=xml
    
    - name: Upload coverage
      uses: codecov/codecov-action@v2
      with:
        file: ./coverage.xml
    
    - name: Security check
      run: |
        pip install safety bandit
        safety check
        bandit -r apps/

  lint:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: 3.9
    
    - name: Install linters
      run: |
        pip install flake8 black isort mypy
    
    - name: Run Black
      run: black --check .
    
    - name: Run isort
      run: isort --check-only .
    
    - name: Run flake8
      run: flake8 .
    
    - name: Run mypy
      run: mypy apps/

  build:
    needs: [test, lint]
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Build Docker image
      run: |
        docker build -t myapp:${{ github.sha }} .
    
    - name: Login to Docker Hub
      uses: docker/login-action@v1
      with:
        username: ${{ secrets.DOCKER_USERNAME }}
        password: ${{ secrets.DOCKER_PASSWORD }}
    
    - name: Push Docker image
      run: |
        docker tag myapp:${{ github.sha }} myrepo/myapp:latest
        docker push myrepo/myapp:latest
        docker tag myapp:${{ github.sha }} myrepo/myapp:${{ github.sha }}
        docker push myrepo/myapp:${{ github.sha }}
```

### Deployment Pipeline

```yaml
# .github/workflows/deploy.yml
name: Deploy

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Deploy to production
      env:
        SSH_PRIVATE_KEY: ${{ secrets.SSH_PRIVATE_KEY }}
        HOST: ${{ secrets.PRODUCTION_HOST }}
        USER: ${{ secrets.PRODUCTION_USER }}
      run: |
        echo "$SSH_PRIVATE_KEY" > key.pem
        chmod 600 key.pem
        
        ssh -i key.pem -o StrictHostKeyChecking=no $USER@$HOST << 'EOF'
          cd /opt/myapp
          git pull origin main
          docker-compose pull
          docker-compose up -d --no-deps --build web
          docker-compose exec -T web python manage.py migrate
          docker-compose exec -T web python manage.py collectstatic --noinput
        EOF
    
    - name: Health check
      run: |
        sleep 10
        curl -f https://myapp.com/health/ || exit 1
    
    - name: Notify Slack
      uses: 8398a7/action-slack@v3
      with:
        status: ${{ job.status }}
        text: 'Deployment to production'
        webhook_url: ${{ secrets.SLACK_WEBHOOK }}
      if: always()
```

---

## 📊 Мониторинг и логирование

### Структурированное логирование

```python
# config/logging.py
import logging.config

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'json': {
            '()': 'pythonjsonlogger.jsonlogger.JsonFormatter',
            'format': '%(asctime)s %(name)s %(levelname)s %(message)s',
        },
    },
    'filters': {
        'require_debug_false': {
            '()': 'django.utils.log.RequireDebugFalse',
        },
    },
    'handlers': {
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
        'file': {
            'level': 'INFO',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': '/var/log/myapp/django.log',
            'maxBytes': 1024 * 1024 * 10,  # 10MB
            'backupCount': 10,
            'formatter': 'json',
        },
        'error_file': {
            'level': 'ERROR',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': '/var/log/myapp/error.log',
            'maxBytes': 1024 * 1024 * 10,
            'backupCount': 10,
            'formatter': 'json',
        },
        'mail_admins': {
            'level': 'ERROR',
            'class': 'django.utils.log.AdminEmailHandler',
            'filters': ['require_debug_false'],
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': False,
        },
        'django.request': {
            'handlers': ['error_file', 'mail_admins'],
            'level': 'ERROR',
            'propagate': False,
        },
        'apps': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': False,
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'INFO',
    },
}
```

### Application Performance Monitoring (APM)

```python
# config/settings_prod.py

# Sentry
import sentry_sdk
from sentry_sdk.integrations.django import DjangoIntegration
from sentry_sdk.integrations.redis import RedisIntegration
from sentry_sdk.integrations.celery import CeleryIntegration

sentry_sdk.init(
    dsn=os.environ.get('SENTRY_DSN'),
    integrations=[
        DjangoIntegration(),
        RedisIntegration(),
        CeleryIntegration(),
    ],
    environment=os.environ.get('ENVIRONMENT', 'production'),
    traces_sample_rate=0.1,  # 10% транзакций
    send_default_pii=False,
    before_send=before_send_filter,
)

def before_send_filter(event, hint):
    """Фильтрация событий перед отправкой в Sentry"""
    # Не отправлять 404 ошибки
    if event.get('logger') == 'django.request':
        if event.get('level') == 'error':
            exc_type = event.get('exception', {}).get('values', [{}])[0].get('type')
            if exc_type == 'Http404':
                return None
    return event
```

### Метрики (Prometheus)

```python
# middleware/metrics.py
from prometheus_client import Counter, Histogram, Gauge
import time

# Метрики
REQUEST_COUNT = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

REQUEST_DURATION = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration',
    ['method', 'endpoint']
)

ACTIVE_REQUESTS = Gauge(
    'http_requests_active',
    'Active HTTP requests'
)

class MetricsMiddleware:
    """Middleware для сбора метрик"""
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        ACTIVE_REQUESTS.inc()
        start_time = time.time()
        
        response = self.get_response(request)
        
        duration = time.time() - start_time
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
```

### Health Check Endpoint

```python
# apps/core/views.py
from django.http import JsonResponse
from django.db import connection
from django.core.cache import cache
import redis

def health_check(request):
    """Эндпоинт для проверки здоровья приложения"""
    health_status = {
        'status': 'healthy',
        'checks': {}
    }
    
    # Проверка БД
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT 1')
        health_status['checks']['database'] = 'ok'
    except Exception as e:
        health_status['status'] = 'unhealthy'
        health_status['checks']['database'] = f'error: {str(e)}'
    
    # Проверка Redis
    try:
        cache.set('health_check', 'ok', 10)
        assert cache.get('health_check') == 'ok'
        health_status['checks']['redis'] = 'ok'
    except Exception as e:
        health_status['status'] = 'unhealthy'
        health_status['checks']['redis'] = f'error: {str(e)}'
    
    status_code = 200 if health_status['status'] == 'healthy' else 503
    return JsonResponse(health_status, status=status_code)
```

---

## ⚡ Производительность

### Асинхронные задачи (Celery)

```python
# config/celery.py
from celery import Celery
import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings_prod')

app = Celery('myapp')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

# config/settings_prod.py
CELERY_BROKER_URL = os.environ.get('REDIS_URL')
CELERY_RESULT_BACKEND = os.environ.get('REDIS_URL')
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = 'UTC'
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_TIME_LIMIT = 30 * 60  # 30 минут

# apps/tasks.py
from celery import shared_task
from django.core.mail import send_mail

@shared_task(bind=True, max_retries=3)
def send_email_task(self, subject, message, recipient_list):
    """Отправка email в фоне"""
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email='noreply@example.com',
            recipient_list=recipient_list,
            fail_silently=False,
        )
    except Exception as exc:
        # Повторная попытка через 5 минут
        raise self.retry(exc=exc, countdown=60 * 5)

@shared_task
def cleanup_old_data():
    """Периодическая очистка старых данных"""
    from datetime import timedelta
    from django.utils import timezone
    from apps.models import Article
    
    threshold = timezone.now() - timedelta(days=365)
    Article.objects.filter(
        created_at__lt=threshold,
        is_archived=True
    ).delete()

# Периодические задачи
from celery.schedules import crontab

CELERY_BEAT_SCHEDULE = {
    'cleanup-daily': {
        'task': 'apps.tasks.cleanup_old_data',
        'schedule': crontab(hour=2, minute=0),  # Каждый день в 2:00
    },
}
```

### Database Connection Pooling

```python
# config/settings_prod.py

# PgBouncer или встроенный пулинг
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('DB_NAME'),
        'USER': os.environ.get('DB_USER'),
        'PASSWORD': os.environ.get('DB_PASSWORD'),
        'HOST': os.environ.get('DB_HOST'),
        'PORT': '5432',
        'CONN_MAX_AGE': 600,  # Держать соединения 10 минут
        'OPTIONS': {
            'connect_timeout': 10,
            'options': '-c statement_timeout=30000',  # 30 секунд
        },
    }
}
```

### Оптимизация запросов

```python
# services/article_service.py
from django.db.models import Prefetch, Count, Q
from apps.articles.models import Article, Comment

class ArticleService:
    """Сервис для работы со статьями"""
    
    @staticmethod
    def get_articles_with_stats():
        """Получить статьи с подсчетом комментариев и лайков"""
        return Article.objects.select_related(
            'author'
        ).prefetch_related(
            Prefetch(
                'comments',
                queryset=Comment.objects.select_related('author')
            )
        ).annotate(
            comments_count=Count('comments'),
            likes_count=Count('likes')
        ).only(
            'id', 'title', 'slug', 'created_at',
            'author__username', 'author__email'
        )
    
    @staticmethod
    def get_popular_articles(limit=10):
        """Получить популярные статьи"""
        return Article.objects.select_related(
            'author'
        ).filter(
            is_published=True
        ).order_by('-views')[:limit]
```

---

## 👥 Командная разработка

### Git Flow

```
main (production)
  ↑
develop (staging)
  ↑
feature/user-auth
feature/payment-integration
hotfix/critical-bug
```

### Соглашения о коммитах

```
<type>(<scope>): <subject>

<body>

<footer>
```

Типы:
- `feat`: Новая функциональность
- `fix`: Исправление бага
- `docs`: Документация
- `style`: Форматирование кода
- `refactor`: Рефакторинг
- `test`: Добавление тестов
- `chore`: Обновление зависимостей, конфигурации

Примеры:
```bash
git commit -m "feat(auth): add two-factor authentication"
git commit -m "fix(api): resolve race condition in user registration"
git commit -m "docs(readme): update installation instructions"
```

### Code Review Checklist

- [ ] Код соответствует стилю проекта
- [ ] Добавлены/обновлены тесты
- [ ] Тесты проходят успешно
- [ ] Документация обновлена
- [ ] Нет хардкода секретов
- [ ] Нет закомментированного кода
- [ ] Оптимизированы запросы к БД
- [ ] Обработаны исключения
- [ ] Логирование добавлено где нужно
- [ ] Миграции БД протестированы
- [ ] Обратная совместимость сохранена

### Pre-commit hooks

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.4.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files
      - id: check-merge-conflict
  
  - repo: https://github.com/psf/black
    rev: 23.1.0
    hooks:
      - id: black
        language_version: python3.9
  
  - repo: https://github.com/pycqa/isort
    rev: 5.12.0
    hooks:
      - id: isort
        args: ["--profile", "black"]
  
  - repo: https://github.com/pycqa/flake8
    rev: 6.0.0
    hooks:
      - id: flake8
        args: ['--max-line-length=100']
  
  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.0.0
    hooks:
      - id: mypy
        additional_dependencies: [types-all]
```

### Настройка окружения для разработки

```bash
# scripts/setup_dev.sh
#!/bin/bash

echo "Setting up development environment..."

# Создание виртуального окружения
python3 -m venv venv
source venv/bin/activate

# Установка зависимостей
pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Копирование .env файла
if [ ! -f .env ]; then
    cp .env.example .env
    echo "Created .env file. Please update it with your settings."
fi

# Миграции
python manage.py migrate

# Создание суперпользователя
python manage.py createsuperuser

# Загрузка тестовых данных
python manage.py loaddata fixtures/initial_data.json

# Установка pre-commit hooks
pre-commit install

echo "Development environment setup complete!"
```

---

## 📚 Документация

### API Documentation (OpenAPI/Swagger)

```python
# config/urls.py
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from rest_framework import permissions

schema_view = get_schema_view(
    openapi.Info(
        title="MyApp API",
        default_version='v1',
        description="API documentation for MyApp",
        terms_of_service="https://www.example.com/terms/",
        contact=openapi.Contact(email="contact@example.com"),
        license=openapi.License(name="MIT License"),
    ),
    public=True,
    permission_classes=[permissions.AllowAny],
)

urlpatterns = [
    path('api/docs/', schema_view.with_ui('swagger', cache_timeout=0)),
    path('api/redoc/', schema_view.with_ui('redoc', cache_timeout=0)),
]
```

### Документация кода

```python
# apps/articles/services.py
from typing import List, Optional
from django.contrib.auth import get_user_model
from .models import Article

User = get_user_model()

class ArticleService:
    """
    Сервис для работы со статьями.
    
    Предоставляет методы для создания, обновления, удаления и
    получения статей с применением бизнес-логики.
    """
    
    @staticmethod
    def create_article(
        author: User,
        title: str,
        content: str,
        tags: Optional[List[str]] = None
    ) -> Article:
        """
        Создает новую статью.
        
        Args:
            author: Автор статьи
            title: Заголовок статьи
            content: Содержание статьи
            tags: Список тегов (опционально)
        
        Returns:
            Article: Созданная статья
        
        Raises:
            ValidationError: Если данные невалидны
        
        Example:
            >>> article = ArticleService.create_article(
            ...     author=user,
            ...     title="My Article",
            ...     content="Article content",
            ...     tags=["python", "django"]
            ... )
        """
        article = Article.objects.create(
            author=author,
            title=title,
            content=content
        )
        
        if tags:
            article.tags.set(tags)
        
        return article
```

### README Template

```markdown
# MyApp

Short description of the project

## Features

- Feature 1
- Feature 2
- Feature 3

## Technology Stack

- Python 3.9+
- Django 3.2+
- PostgreSQL 13+
- Redis 6+
- Celery 5+

## Installation

### Prerequisites

- Python 3.9 or higher
- PostgreSQL
- Redis

### Setup

1. Clone the repository
```bash
git clone https://github.com/username/myapp.git
cd myapp
```

2. Create virtual environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies
```bash
pip install -r requirements.txt
```

4. Set up environment variables
```bash
cp .env.example .env
# Edit .env with your settings
```

5. Run migrations
```bash
python manage.py migrate
```

6. Create superuser
```bash
python manage.py createsuperuser
```

7. Run development server
```bash
python manage.py runserver
```

## Testing

```bash
pytest
```

## Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md)

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md)

## License

MIT License
```

---

## 🚀 Инфраструктура

### Docker Production Setup

```dockerfile
# Dockerfile.prod
FROM python:3.9-slim as builder

# Установка системных зависимостей
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Создание пользователя
RUN useradd -m -u 1000 appuser

WORKDIR /app

# Установка Python зависимостей
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Production stage
FROM python:3.9-slim

RUN apt-get update && apt-get install -y \
    postgresql-client \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

RUN useradd -m -u 1000 appuser

WORKDIR /app

# Копирование зависимостей из builder
COPY --from=builder /usr/local/lib/python3.9/site-packages /usr/local/lib/python3.9/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Копирование приложения
COPY --chown=appuser:appuser . .

# Сборка статики
RUN python manage.py collectstatic --noinput

USER appuser

EXPOSE 8000

CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "4", "--threads", "2"]
```

### Docker Compose Production

```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  web:
    build:
      context: .
      dockerfile: Dockerfile.prod
    image: myapp:latest
    command: gunicorn config.wsgi:application --bind 0.0.0.0:8000
    volumes:
      - static_volume:/app/staticfiles
      - media_volume:/app/media
    expose:
      - 8000
    env_file:
      - .env.prod
    depends_on:
      - db
      - redis
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health/"]
      interval: 30s
      timeout: 10s
      retries: 3
  
  nginx:
    image: nginx:alpine
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - static_volume:/app/staticfiles:ro
      - media_volume:/app/media:ro
      - ./ssl:/etc/nginx/ssl:ro
    ports:
      - "80:80"
      - "443:443"
    depends_on:
      - web
    restart: unless-stopped
  
  db:
    image: postgres:13
    volumes:
      - postgres_data:/var/lib/postgresql/data
    env_file:
      - .env.prod
    restart: unless-stopped
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER}"]
      interval: 10s
      timeout: 5s
      retries: 5
  
  redis:
    image: redis:6-alpine
    command: redis-server --appendonly yes
    volumes:
      - redis_data:/data
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5
  
  celery_worker:
    build:
      context: .
      dockerfile: Dockerfile.prod
    command: celery -A config worker -l info
    volumes:
      - media_volume:/app/media
    env_file:
      - .env.prod
    depends_on:
      - db
      - redis
    restart: unless-stopped
  
  celery_beat:
    build:
      context: .
      dockerfile: Dockerfile.prod
    command: celery -A config beat -l info
    env_file:
      - .env.prod
    depends_on:
      - redis
    restart: unless-stopped

volumes:
  postgres_data:
  redis_data:
  static_volume:
  media_volume:
```

### Kubernetes Deployment

```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: django-app
  labels:
    app: django
spec:
  replicas: 3
  selector:
    matchLabels:
      app: django
  template:
    metadata:
      labels:
        app: django
    spec:
      containers:
      - name: django
        image: myapp:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: django-secrets
              key: database-url
        - name: REDIS_URL
          valueFrom:
            secretKeyRef:
              name: django-secrets
              key: redis-url
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health/
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health/
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: django-service
spec:
  selector:
    app: django
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: LoadBalancer
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: django-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: django-app
  minReplicas: 3
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

---

## 📋 Production Checklist

### Перед запуском

#### Безопасность
- [ ] `DEBUG = False` в production
- [ ] Секретные ключи в переменных окружения
- [ ] HTTPS настроен
- [ ] Security headers настроены
- [ ] CORS правильно настроен
- [ ] Rate limiting включен
- [ ] SQL injection защита проверена
- [ ] XSS защита проверена
- [ ] CSRF защита включена

#### Производительность
- [ ] Кеширование настроено
- [ ] CDN настроен для статики
- [ ] Database индексы созданы
- [ ] Database connection pooling настроен
- [ ] Async tasks (Celery) настроены
- [ ] Gunicorn/uWSGI правильно настроен

#### Мониторинг
- [ ] Логирование настроено
- [ ] APM (Sentry) настроен
- [ ] Метрики (Prometheus) настроены
- [ ] Health check endpoint создан
- [ ] Alerts настроены

#### Резервное копирование
- [ ] Database backup стратегия
- [ ] Media files backup
- [ ] Restore процедура протестирована

#### Документация
- [ ] README обновлен
- [ ] API документация актуальна
- [ ] Deployment guide написан
- [ ] Runbook для операций создан

---

## 🔧 Полезные инструменты

### Development
- **Black**: Форматирование кода
- **isort**: Сортировка импортов
- **flake8**: Линтинг
- **mypy**: Статическая типизация
- **pre-commit**: Git hooks

### Testing
- **pytest**: Тестирование
- **pytest-cov**: Coverage
- **factory-boy**: Фикстуры
- **Faker**: Генерация данных

### Monitoring
- **Sentry**: Error tracking
- **Prometheus**: Метрики
- **Grafana**: Визуализация
- **ELK Stack**: Логирование

### Performance
- **Django Debug Toolbar**: Отладка запросов
- **django-silk**: Профилирование
- **locust**: Нагрузочное тестирование

---

## 📖 Дополнительные ресурсы

- [Django Best Practices](https://learndjango.com/tutorials/django-best-practices)
- [12 Factor App](https://12factor.net/)
- [Django Deployment Checklist](https://docs.djangoproject.com/en/stable/howto/deployment/checklist/)
- [PostgreSQL Performance Tuning](https://wiki.postgresql.org/wiki/Performance_Optimization)
- [Redis Best Practices](https://redis.io/topics/best-practices)

---

Создано: 2026-02-07
