# Руководство по развертыванию (Deployment Guide)

## 📋 Содержание

1. [Подготовка к deployment](#подготовка-к-deployment)
2. [Локальная проверка](#локальная-проверка)
3. [Развертывание на сервере](#развертывание-на-сервере)
4. [Docker deployment](#docker-deployment)
5. [Kubernetes deployment](#kubernetes-deployment)
6. [AWS deployment](#aws-deployment)
7. [Мониторинг после deployment](#мониторинг-после-deployment)

---

## 🔧 Подготовка к deployment

### 1. Проверка кода

```bash
# Запуск всех тестов
pytest

# Проверка покрытия кода тестами
pytest --cov --cov-report=html

# Линтинг
black --check .
isort --check-only .
flake8 .
mypy apps/

# Проверка безопасности
safety check
bandit -r apps/
```

### 2. Проверка готовности к production

```bash
# Запустить custom management command
python manage.py check_deployment --strict
```

### 3. Настройка переменных окружения

Создайте `.env.prod` файл:

```bash
# Django
SECRET_KEY=your-super-secret-key-here
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
ENVIRONMENT=production

# Database
DB_NAME=production_db
DB_USER=prod_user
DB_PASSWORD=strong_password
DB_HOST=db.example.com
DB_PORT=5432

# Redis
REDIS_URL=redis://redis.example.com:6379/0

# Email
EMAIL_HOST=smtp.sendgrid.net
EMAIL_PORT=587
EMAIL_HOST_USER=apikey
EMAIL_HOST_PASSWORD=your-sendgrid-api-key

# Sentry
SENTRY_DSN=https://your-sentry-dsn@sentry.io/project-id

# Admin
ADMIN_URL=secret-admin-path/
ADMINS=Admin:admin@example.com
```

### 4. Создание базы данных

```sql
-- PostgreSQL
CREATE DATABASE production_db;
CREATE USER prod_user WITH PASSWORD 'strong_password';
ALTER ROLE prod_user SET client_encoding TO 'utf8';
ALTER ROLE prod_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE prod_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE production_db TO prod_user;
```

---

## 🧪 Локальная проверка

### 1. Проверка production настроек локально

```bash
# Использовать production settings
export DJANGO_SETTINGS_MODULE=config.settings_enhanced_prod

# Загрузить переменные окружения
export $(cat .env.prod | xargs)

# Запустить проверки
python manage.py check --deploy

# Запустить сервер (с gunicorn как в production)
gunicorn config.wsgi:application --bind 0.0.0.0:8000
```

### 2. Сбор статических файлов

```bash
python manage.py collectstatic --noinput
```

### 3. Миграции

```bash
python manage.py migrate
```

---

## 🖥️ Развертывание на сервере

### 1. Установка зависимостей на сервере

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3.9 python3-pip python3-venv postgresql nginx redis-server

# Создание пользователя для приложения
sudo useradd -m -s /bin/bash appuser

# Переключение на пользователя
sudo su - appuser
```

### 2. Клонирование репозитория

```bash
cd /opt
git clone https://github.com/yourusername/yourproject.git myapp
cd myapp
```

### 3. Настройка виртуального окружения

```bash
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Настройка переменных окружения

```bash
# Создание .env файла
nano .env

# Загрузка переменных
export $(cat .env | xargs)
```

### 5. Настройка базы данных

```bash
python manage.py migrate
python manage.py createsuperuser
```

### 6. Сбор статических файлов

```bash
python manage.py collectstatic --noinput
```

### 7. Настройка Gunicorn

Создайте systemd service файл:

```bash
sudo nano /etc/systemd/system/myapp.service
```

```ini
[Unit]
Description=MyApp Gunicorn daemon
After=network.target

[Service]
User=appuser
Group=www-data
WorkingDirectory=/opt/myapp
Environment="PATH=/opt/myapp/venv/bin"
EnvironmentFile=/opt/myapp/.env
ExecStart=/opt/myapp/venv/bin/gunicorn \
    --workers 4 \
    --threads 2 \
    --worker-class gthread \
    --bind unix:/opt/myapp/myapp.sock \
    --access-logfile /var/log/myapp/access.log \
    --error-logfile /var/log/myapp/error.log \
    --log-level info \
    config.wsgi:application

[Install]
WantedBy=multi-user.target
```

Запустите сервис:

```bash
sudo systemctl start myapp
sudo systemctl enable myapp
sudo systemctl status myapp
```

### 8. Настройка Nginx

```bash
sudo nano /etc/nginx/sites-available/myapp
```

```nginx
upstream myapp {
    server unix:/opt/myapp/myapp.sock fail_timeout=0;
}

server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    
    # Redirect to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;
    
    # SSL
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    
    # Security headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains; preload" always;
    add_header X-Frame-Options "DENY" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    
    # Logs
    access_log /var/log/nginx/myapp_access.log;
    error_log /var/log/nginx/myapp_error.log;
    
    # Client body size
    client_max_body_size 50M;
    
    # Static files
    location /static/ {
        alias /opt/myapp/staticfiles/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
    
    # Media files
    location /media/ {
        alias /opt/myapp/media/;
        expires 30d;
    }
    
    # Health check
    location /health/ {
        proxy_pass http://myapp;
        access_log off;
    }
    
    # Application
    location / {
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_pass http://myapp;
        
        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
}
```

Активируйте конфигурацию:

```bash
sudo ln -s /etc/nginx/sites-available/myapp /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 9. Установка SSL сертификата (Let's Encrypt)

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

### 10. Настройка Celery (опционально)

```bash
sudo nano /etc/systemd/system/celery.service
```

```ini
[Unit]
Description=Celery Service
After=network.target

[Service]
Type=forking
User=appuser
Group=www-data
EnvironmentFile=/opt/myapp/.env
WorkingDirectory=/opt/myapp
ExecStart=/opt/myapp/venv/bin/celery -A config worker -l info --detach

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl start celery
sudo systemctl enable celery
```

---

## 🐳 Docker Deployment

### 1. Production Dockerfile

Уже создан в `Dockerfile.prod`

### 2. Docker Compose для production

```bash
docker-compose -f docker-compose.prod.yml up -d
```

### 3. Миграции в Docker

```bash
docker-compose -f docker-compose.prod.yml exec web python manage.py migrate
docker-compose -f docker-compose.prod.yml exec web python manage.py createsuperuser
docker-compose -f docker-compose.prod.yml exec web python manage.py collectstatic --noinput
```

### 4. Проверка логов

```bash
docker-compose -f docker-compose.prod.yml logs -f web
```

---

## ☸️ Kubernetes Deployment

### 1. Создание namespace

```bash
kubectl create namespace myapp-prod
```

### 2. Создание secrets

```bash
kubectl create secret generic myapp-secrets \
    --from-literal=secret-key=your-secret-key \
    --from-literal=database-url=postgresql://user:pass@host:5432/db \
    --from-literal=redis-url=redis://redis:6379/0 \
    -n myapp-prod
```

### 3. Применение конфигурации

```bash
kubectl apply -f k8s/ -n myapp-prod
```

### 4. Проверка статуса

```bash
kubectl get pods -n myapp-prod
kubectl get services -n myapp-prod
kubectl logs -f deployment/django-app -n myapp-prod
```

---

## ☁️ AWS Deployment

### Использование AWS Elastic Beanstalk

1. **Установка EB CLI**

```bash
pip install awsebcli
```

2. **Инициализация**

```bash
eb init -p python-3.9 myapp
```

3. **Создание окружения**

```bash
eb create myapp-prod
```

4. **Настройка переменных окружения**

```bash
eb setenv SECRET_KEY=your-secret-key \
    DEBUG=False \
    ALLOWED_HOSTS=myapp.elasticbeanstalk.com
```

5. **Deployment**

```bash
eb deploy
```

### Использование ECS (Elastic Container Service)

1. **Создание ECR repository**

```bash
aws ecr create-repository --repository-name myapp
```

2. **Build и push Docker image**

```bash
docker build -t myapp .
docker tag myapp:latest AWS_ACCOUNT.dkr.ecr.REGION.amazonaws.com/myapp:latest
docker push AWS_ACCOUNT.dkr.ecr.REGION.amazonaws.com/myapp:latest
```

3. **Создание ECS cluster, task definition, и service через AWS Console или CloudFormation**

---

## 📊 Мониторинг после deployment

### 1. Проверка health endpoint

```bash
curl https://yourdomain.com/health/
```

Ожидаемый ответ:
```json
{
  "status": "healthy",
  "timestamp": 1234567890,
  "checks": {
    "database": {"status": "ok", "message": "Database connection is healthy"},
    "cache": {"status": "ok", "message": "Cache is healthy"}
  }
}
```

### 2. Мониторинг логов

```bash
# Gunicorn logs
tail -f /var/log/myapp/error.log
tail -f /var/log/myapp/access.log

# Nginx logs
tail -f /var/log/nginx/myapp_error.log
tail -f /var/log/nginx/myapp_access.log

# Django logs
tail -f /opt/myapp/logs/django.log
```

### 3. Мониторинг процессов

```bash
# Проверка статуса сервисов
sudo systemctl status myapp
sudo systemctl status nginx
sudo systemctl status celery

# Проверка использования ресурсов
htop
```

### 4. Мониторинг базы данных

```bash
# PostgreSQL
sudo -u postgres psql
\c production_db
SELECT * FROM pg_stat_activity;
```

---

## 🔄 Обновление приложения

### Rolling update (без downtime)

```bash
# 1. Backup базы данных
pg_dump -h localhost -U prod_user production_db > backup_$(date +%Y%m%d_%H%M%S).sql

# 2. Переход в директорию приложения
cd /opt/myapp

# 3. Pull последних изменений
git pull origin main

# 4. Обновление зависимостей
source venv/bin/activate
pip install -r requirements.txt

# 5. Миграции
python manage.py migrate

# 6. Сбор статики
python manage.py collectstatic --noinput

# 7. Проверка deployment
python manage.py check_deployment

# 8. Перезапуск сервисов (один за другим для zero-downtime)
sudo systemctl reload myapp
sudo systemctl restart celery

# 9. Проверка health endpoint
curl https://yourdomain.com/health/
```

---

## 🆘 Rollback

Если что-то пошло не так:

```bash
# 1. Откат кода
git reset --hard HEAD~1

# 2. Откат миграций (если нужно)
python manage.py migrate app_name migration_name

# 3. Перезапуск сервиса
sudo systemctl restart myapp

# 4. Восстановление БД из backup (крайний случай)
psql -h localhost -U prod_user production_db < backup_20240207_120000.sql
```

---

## ✅ Post-Deployment Checklist

- [ ] Health check endpoint работает
- [ ] SSL сертификат установлен и работает
- [ ] Все статические файлы загружаются
- [ ] Аутентификация работает
- [ ] Email отправка работает
- [ ] Celery задачи выполняются
- [ ] Логи пишутся правильно
- [ ] Мониторинг настроен (Sentry, CloudWatch, etc.)
- [ ] Backup настроен
- [ ] Firewall настроен
- [ ] Security headers настроены
- [ ] Rate limiting работает
- [ ] Admin панель доступна только через HTTPS
- [ ] Документация обновлена

---

## 📚 Дополнительные ресурсы

- [Django Deployment Checklist](https://docs.djangoproject.com/en/stable/howto/deployment/checklist/)
- [Nginx Best Practices](https://www.nginx.com/blog/nginx-caching-guide/)
- [PostgreSQL Performance Tuning](https://wiki.postgresql.org/wiki/Performance_Optimization)
- [Docker Production Best Practices](https://docs.docker.com/develop/dev-best-practices/)
