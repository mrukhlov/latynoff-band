# Django Production-Ready Starter

> 🚀 Production-ready Django starter с полным набором инструментов для масштабирования и командной разработки

[![CI](https://github.com/yourorg/yourproject/workflows/CI/badge.svg)](https://github.com/yourorg/yourproject/actions)
[![Coverage](https://codecov.io/gh/yourorg/yourproject/branch/main/graph/badge.svg)](https://codecov.io/gh/yourorg/yourproject)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Django 3.1+](https://img.shields.io/badge/django-3.1+-green.svg)](https://www.djangoproject.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## 🌟 Особенности

### Production-Ready Features

- ✅ **Безопасность из коробки**: HTTPS, HSTS, CSP, security headers
- ✅ **Масштабирование**: Redis кеширование, database pooling, Celery для async задач
- ✅ **Мониторинг**: Health checks, Prometheus metrics, Sentry integration
- ✅ **CI/CD**: GitHub Actions workflows для тестирования и deployment
- ✅ **Docker**: Production-ready Docker и Kubernetes конфигурации
- ✅ **Тестирование**: pytest, 80%+ coverage requirement
- ✅ **Code Quality**: Black, isort, flake8, mypy, pre-commit hooks
- ✅ **Документация**: Исчерпывающие guides для production и команды

### Development Features

- 🔐 Аутентификация через django-allauth (email/social)
- 🎨 Bootstrap 4 UI из коробки
- 📝 Crispy forms для красивых форм
- 🐛 Debug toolbar для разработки
- 📊 Admin панель с security best practices
- 🔄 Auto-reload и hot-reload для разработки

---

## 📚 Документация

| Документ | Описание |
|----------|----------|
| [PRODUCTION_READINESS.md](./PRODUCTION_READINESS.md) | 📘 Полное руководство по production-ready приложениям |
| [DEPLOYMENT.md](./DEPLOYMENT.md) | 🚀 Пошаговое руководство по deployment |
| [TEAM_GUIDE.md](./TEAM_GUIDE.md) | 👥 Руководство для команды разработчиков |
| [CONTRIBUTING.md](./CONTRIBUTING.md) | 🤝 Как внести вклад в проект |

---

## 🚀 Быстрый старт

### Требования

- Python 3.9+
- PostgreSQL 13+ (или SQLite для dev)
- Redis 6+ (опционально, для кеширования)
- Git

### Установка (автоматическая)

```bash
# Клонирование репозитория
git clone https://github.com/yourorg/yourproject.git
cd yourproject

# Запуск скрипта установки
./scripts/setup_dev.sh
```

### Установка (вручную)

```bash
# 1. Создание виртуального окружения
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 2. Установка зависимостей
pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-dev.txt

# 3. Настройка переменных окружения
cp .env.example .env
# Отредактируйте .env с вашими настройками

# 4. Установка pre-commit hooks
pre-commit install

# 5. Миграции базы данных
python manage.py migrate

# 6. Создание суперпользователя
python manage.py createsuperuser

# 7. Создание тестовых данных (опционально)
python manage.py create_test_data --users=10

# 8. Запуск сервера разработки
python manage.py runserver
```

Откройте браузер: http://localhost:8000

---

## 🛠️ Использование Makefile

Для упрощения разработки доступен `Makefile` с полезными командами:

```bash
make help              # Показать все доступные команды
make install           # Установить все зависимости
make test              # Запустить тесты с coverage
make lint              # Проверить код линтерами
make format            # Автоформатирование кода
make run               # Запустить dev сервер
make migrate           # Применить миграции
make shell             # Открыть Django shell
make check-deploy      # Проверить готовность к deployment
```

**Полный список команд**: `make help`

---

## 🧪 Тестирование

```bash
# Запустить все тесты
make test

# Быстрые тесты (без медленных)
make test-fast

# Конкретный файл
pytest apps/users/tests/test_models.py

# С coverage HTML отчетом
make coverage-html
```

### Требования к тестам

- ✅ Минимум 80% покрытие кода
- ✅ Все тесты должны проходить перед коммитом
- ✅ Unit тесты для бизнес-логики
- ✅ Integration тесты для API

---

## 🎨 Code Quality

### Автоматическое форматирование

```bash
make format  # Black + isort
```

### Проверка стиля

```bash
make lint    # Black + isort + flake8 + mypy
```

### Pre-commit hooks

Автоматически запускаются при каждом коммите:

- Black (форматирование)
- isort (сортировка импортов)
- flake8 (линтинг)
- mypy (type checking)
- bandit (security check)

```bash
# Установка
pre-commit install

# Запуск вручную
pre-commit run --all-files
```

---

## 🐳 Docker

### Development

```bash
docker-compose up -d
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser
```

### Production

```bash
docker-compose -f docker-compose.prod.yml up -d
docker-compose -f docker-compose.prod.yml exec web python manage.py migrate
docker-compose -f docker-compose.prod.yml exec web python manage.py collectstatic --noinput
```

См. [DEPLOYMENT.md](./DEPLOYMENT.md) для детального руководства.

---

## 📊 Архитектура

```
┌─────────────────────────────────────────────────────┐
│                   Load Balancer                     │
│                     (Nginx)                         │
└──────────────────┬──────────────────────────────────┘
                   │
        ┌──────────┴──────────┐
        ▼                     ▼
┌───────────────┐     ┌───────────────┐
│  Django App   │ ... │  Django App   │
│  (Gunicorn)   │     │  (Gunicorn)   │
└───────┬───────┘     └───────┬───────┘
        │                     │
        └──────────┬──────────┘
                   │
        ┌──────────┴──────────┐
        ▼                     ▼
┌───────────────┐     ┌───────────────┐
│  PostgreSQL   │     │     Redis     │
│   (Primary)   │     │   (Cache)     │
└───────────────┘     └───────────────┘
        │
        ▼
┌───────────────┐
│  PostgreSQL   │
│   (Replica)   │
└───────────────┘
```

---

## 🔧 Конфигурация

### Переменные окружения

Все конфигурации через `.env` файл:

```bash
# Django
SECRET_KEY=your-secret-key
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/dbname

# Redis
REDIS_URL=redis://localhost:6379/0

# Email
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-password

# Sentry (мониторинг)
SENTRY_DSN=https://your-dsn@sentry.io/project-id
```

См. `.env.example` для полного списка.

---

## 📈 Мониторинг и Health Checks

### Health Check Endpoints

```bash
# Общий health check
curl http://localhost:8000/health/

# Kubernetes readiness
curl http://localhost:8000/health/readiness/

# Kubernetes liveness
curl http://localhost:8000/health/liveness/
```

### Мониторинг

- **Sentry**: Error tracking и performance monitoring
- **Prometheus**: Метрики приложения
- **Grafana**: Визуализация метрик
- **CloudWatch**: AWS логи и метрики (для AWS deployment)

---

## 🚀 Deployment

### Проверка перед deployment

```bash
# Полная проверка
make deploy-check

# Или по шагам:
make lint           # Проверка стиля
make test           # Тесты
make security       # Security check
make check-deploy   # Django deployment checklist
```

### Варианты deployment

1. **Традиционный сервер** (Linux VPS)
   ```bash
   # См. DEPLOYMENT.md секция "Развертывание на сервере"
   ```

2. **Docker + Docker Compose**
   ```bash
   docker-compose -f docker-compose.prod.yml up -d
   ```

3. **Kubernetes**
   ```bash
   kubectl apply -f k8s/
   ```

4. **AWS Elastic Beanstalk**
   ```bash
   eb create production-env
   ```

5. **Heroku**
   ```bash
   git push heroku main
   ```

**Полное руководство**: [DEPLOYMENT.md](./DEPLOYMENT.md)

---

## 👥 Для команды разработчиков

### Workflow

1. Создайте feature branch от `develop`
2. Разработка + тесты
3. Commit с conventional commits
4. Push и создайте Pull Request
5. Code review
6. Merge в `develop`

### Соглашения о коммитах

```bash
git commit -m "feat(auth): add password reset"
git commit -m "fix(api): handle null values"
git commit -m "docs(readme): update setup instructions"
```

**Подробнее**: [TEAM_GUIDE.md](./TEAM_GUIDE.md)

---

## 📁 Структура проекта

```
project/
├── .github/
│   └── workflows/          # CI/CD pipelines
├── apps/
│   ├── core/              # Общие утилиты, middleware
│   │   ├── middleware/    # Custom middleware
│   │   ├── management/    # Management commands
│   │   └── views.py       # Health checks
│   ├── accounts/          # Пользователи
│   └── pages/             # Статические страницы
├── config/                # Django конфигурация
│   ├── settings_dev.py    # Development settings
│   ├── settings_enhanced_prod.py  # Production settings
│   ├── urls.py
│   └── wsgi.py
├── static/                # Статические файлы
├── templates/             # HTML шаблоны
├── logs/                  # Логи приложения
├── backups/               # Database backups
├── scripts/               # Utility scripts
├── .env.example           # Пример переменных окружения
├── .pre-commit-config.yaml
├── docker-compose.yml     # Development
├── docker-compose.prod.yml  # Production
├── Dockerfile
├── Makefile              # Команды для разработки
├── pyproject.toml        # Python tooling config
├── pytest.ini            # Pytest config
├── requirements.txt      # Production dependencies
└── requirements-dev.txt  # Development dependencies
```

---

## 🔐 Безопасность

### Встроенная защита

- ✅ HTTPS redirect
- ✅ HSTS headers
- ✅ Content Security Policy
- ✅ XSS protection
- ✅ CSRF protection
- ✅ SQL injection protection (Django ORM)
- ✅ Rate limiting
- ✅ Secure cookies
- ✅ Security headers middleware

### Security checklist

```bash
# Запустить security проверки
make security

# Django deployment checklist
python manage.py check --deploy
```

---

## 📝 Management Commands

### Кастомные команды

```bash
# Проверка готовности к deployment
python manage.py check_deployment [--strict]

# Генерация SECRET_KEY
python manage.py generate_secret_key

# Создание тестовых данных
python manage.py create_test_data [--users=N]
```

---

## 🤝 Contributing

Мы приветствуем вклад в проект! См. [CONTRIBUTING.md](./CONTRIBUTING.md) и [TEAM_GUIDE.md](./TEAM_GUIDE.md)

### Процесс

1. Fork репозитория
2. Создайте feature branch
3. Commit изменения (conventional commits)
4. Push в ваш fork
5. Создайте Pull Request

---

## 📄 Лицензия

[MIT License](LICENSE)

---

## 🙏 Acknowledgments

Основано на [DjangoX](https://github.com/wsvincent/djangox) с добавлением production-ready инструментов и best practices.

---

## 📞 Поддержка

- 📧 Email: support@example.com
- 💬 Slack: #development
- 📝 Issues: [GitHub Issues](https://github.com/yourorg/yourproject/issues)
- 📖 Docs: [Full Documentation](./PRODUCTION_READINESS.md)

---

## 🗺️ Roadmap

- [ ] GraphQL API
- [ ] WebSocket support
- [ ] Multi-tenancy
- [ ] Advanced analytics
- [ ] Mobile app integration
- [ ] Microservices architecture templates

---

**Сделано с ❤️ для production-ready разработки**
