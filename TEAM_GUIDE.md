# Руководство для команды разработчиков

## 👥 Для новых участников команды

### Приветствуем в команде! 🎉

Это руководство поможет вам быстро влиться в разработку и следовать принятым в проекте стандартам.

---

## 🚀 Быстрый старт

### 1. Клонирование репозитория

```bash
git clone https://github.com/yourorg/yourproject.git
cd yourproject
```

### 2. Настройка окружения

```bash
# Использование Makefile (рекомендуется)
make setup-dev

# Или вручную:
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install -r requirements-dev.txt
pre-commit install
```

### 3. Настройка переменных окружения

```bash
cp .env.example .env
# Отредактируйте .env с вашими локальными настройками
```

### 4. Миграции и тестовые данные

```bash
make migrate
make test-data
```

### 5. Запуск сервера

```bash
make run
# Или: python manage.py runserver
```

Приложение доступно на http://localhost:8000

---

## 📝 Workflow разработки

### Git Flow

Мы используем упрощенный Git Flow:

```
main (production)
  ↓
develop (staging)
  ↓
feature/your-feature-name
hotfix/critical-bug-fix
```

### Создание новой функциональности

```bash
# 1. Переключиться на develop
git checkout develop
git pull origin develop

# 2. Создать feature branch
git checkout -b feature/user-profile-page

# 3. Разработка...
# (делайте коммиты часто!)

# 4. Перед push - проверка
make ci  # Запустит линтеры и тесты

# 5. Push
git push origin feature/user-profile-page

# 6. Создать Pull Request в develop
```

### Соглашения о коммитах

Используем [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Типы:**
- `feat`: новая функциональность
- `fix`: исправление бага
- `docs`: документация
- `style`: форматирование, отступы
- `refactor`: рефакторинг кода
- `test`: добавление тестов
- `chore`: обновление зависимостей, настройки

**Примеры:**

```bash
git commit -m "feat(auth): add password reset functionality"
git commit -m "fix(api): handle null values in user endpoint"
git commit -m "docs(readme): update installation instructions"
git commit -m "refactor(models): optimize database queries"
git commit -m "test(users): add integration tests for registration"
```

**Правила:**
- Используйте настоящее время ("add" не "added")
- Первая строка до 72 символов
- Детали в body (опционально)
- Ссылки на issues в footer

---

## 🧪 Тестирование

### Запуск тестов

```bash
# Все тесты
make test

# Быстрые тесты (без медленных)
make test-fast

# Конкретный файл
pytest apps/users/tests/test_models.py

# Конкретный тест
pytest apps/users/tests/test_models.py::TestUserModel::test_create_user

# С покрытием
make test
# HTML отчет в htmlcov/index.html
```

### Написание тестов

```python
# apps/users/tests/test_models.py
import pytest
from django.contrib.auth import get_user_model

User = get_user_model()

@pytest.mark.django_db
class TestUserModel:
    """Тесты для модели User"""
    
    def test_create_user(self):
        """Тест создания пользователя"""
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        assert user.username == 'testuser'
        assert user.email == 'test@example.com'
        assert user.check_password('testpass123')
    
    def test_user_str_representation(self):
        """Тест строкового представления"""
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com'
        )
        
        assert str(user) == 'testuser'
```

**Требования:**
- Минимум 80% покрытие кода
- Тесты для всех новых функций
- Тесты проходят до создания PR

---

## 🎨 Стиль кода

### Python

Используем:
- **Black** для форматирования
- **isort** для сортировки импортов
- **flake8** для линтинга
- **mypy** для type checking

```bash
# Проверка стиля
make lint

# Автоформатирование
make format
```

### Правила:
- Максимальная длина строки: 100 символов
- Используйте type hints где возможно
- Docstrings для всех классов и функций
- Осмысленные имена переменных

**Пример:**

```python
from typing import Optional, List
from django.contrib.auth import get_user_model

User = get_user_model()


class UserService:
    """
    Сервис для работы с пользователями.
    
    Предоставляет методы для создания, обновления и удаления пользователей.
    """
    
    @staticmethod
    def create_user(
        username: str,
        email: str,
        password: str,
        is_active: bool = True
    ) -> User:
        """
        Создает нового пользователя.
        
        Args:
            username: Имя пользователя
            email: Email адрес
            password: Пароль
            is_active: Активен ли пользователь
        
        Returns:
            User: Созданный пользователь
        
        Raises:
            ValueError: Если email уже существует
        """
        if User.objects.filter(email=email).exists():
            raise ValueError(f"User with email {email} already exists")
        
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            is_active=is_active
        )
        
        return user
```

---

## 🗂️ Структура проекта

```
project/
├── .github/                # GitHub Actions workflows
├── apps/                   # Django приложения
│   ├── core/              # Общие утилиты
│   │   ├── middleware/    # Custom middleware
│   │   ├── management/    # Management commands
│   │   └── views.py       # Health checks
│   └── users/             # Приложение пользователей
├── config/                # Настройки проекта
│   ├── settings_dev.py    # Development settings
│   ├── settings_prod.py   # Production settings
│   ├── urls.py            # URL конфигурация
│   └── wsgi.py            # WSGI конфигурация
├── static/                # Статические файлы
├── templates/             # HTML шаблоны
├── tests/                 # Тесты
├── .env.example           # Пример переменных окружения
├── .pre-commit-config.yaml
├── docker-compose.yml
├── Makefile              # Команды для разработки
├── pyproject.toml        # Конфигурация инструментов
├── pytest.ini            # Конфигурация pytest
└── requirements.txt      # Python зависимости
```

---

## 🔄 Code Review

### Создание Pull Request

**Checklist перед созданием PR:**

- [ ] Код отформатирован (`make format`)
- [ ] Линтеры проходят (`make lint`)
- [ ] Все тесты проходят (`make test`)
- [ ] Покрытие тестами >= 80%
- [ ] Добавлена/обновлена документация
- [ ] Миграции созданы (если нужно)
- [ ] Нет закомментированного кода
- [ ] Нет console.log / print для отладки
- [ ] .env файлы не содержат реальных секретов

**Шаблон PR:**

```markdown
## Описание
Краткое описание изменений

## Тип изменений
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Как протестировать
1. Шаг 1
2. Шаг 2
3. Ожидаемый результат

## Checklist
- [ ] Код соответствует стилю проекта
- [ ] Добавлены тесты
- [ ] Документация обновлена
- [ ] Изменения протестированы локально

## Screenshots (если применимо)

## Связанные issues
Closes #123
```

### Процесс Review

1. **Автоматические проверки** - CI должен пройти
2. **Code review** - минимум 1 approve от команды
3. **Тестирование** - reviewer проверяет функциональность
4. **Merge** - используем "Squash and merge"

---

## 🐛 Debugging

### Django Debug Toolbar

Доступен в development на `/__debug__/`

### Logging

```python
import logging

logger = logging.getLogger(__name__)

def my_view(request):
    logger.info(f"User {request.user.id} accessed my_view")
    logger.warning("Something suspicious happened")
    logger.error("An error occurred", exc_info=True)
```

### Django Shell

```bash
make shell
# Или: python manage.py shell
```

```python
# В shell
from django.contrib.auth import get_user_model
User = get_user_model()

# Проверка пользователей
users = User.objects.all()
for user in users:
    print(user.username, user.email)
```

---

## 📊 База данных

### Миграции

```bash
# Создать миграции
make makemigrations

# Применить миграции
make migrate

# Откат последней миграции
python manage.py migrate app_name migration_name

# Показать все миграции
python manage.py showmigrations

# SQL для миграции (без применения)
python manage.py sqlmigrate app_name migration_name
```

### Правила работы с миграциями

1. **Никогда не изменяйте** применённые миграции
2. **Всегда тестируйте** миграции локально
3. **Используйте** `RunPython` для data migrations
4. **Делайте** миграции атомарными и небольшими
5. **Проверяйте** обратную совместимость

---

## 🔒 Безопасность

### Что НЕ делать:

❌ Коммитить секреты в git
❌ Хардкодить пароли/ключи
❌ Отключать CSRF защиту
❌ Использовать `raw` SQL без параметризации
❌ Доверять пользовательскому вводу

### Что делать:

✅ Использовать переменные окружения
✅ Валидировать все входные данные
✅ Использовать Django ORM
✅ Проверять права доступа
✅ Логировать подозрительную активность

---

## 📚 Полезные ресурсы

### Документация
- [Django Documentation](https://docs.djangoproject.com/)
- [Django Best Practices](https://learndjango.com/tutorials/django-best-practices)
- [pytest Documentation](https://docs.pytest.org/)
- [Git Flow](https://nvie.com/posts/a-successful-git-branching-model/)

### Внутренние документы
- [PRODUCTION_READINESS.md](./PRODUCTION_READINESS.md) - Production best practices
- [DEPLOYMENT.md](./DEPLOYMENT.md) - Deployment guide
- [README.md](./README.md) - Основная документация

### Инструменты
- [Django Debug Toolbar](https://django-debug-toolbar.readthedocs.io/)
- [pytest-django](https://pytest-django.readthedocs.io/)
- [Black](https://black.readthedocs.io/)
- [Sentry](https://sentry.io/)

---

## 💬 Коммуникация

### Каналы связи

- **Slack**: #development - общие вопросы
- **Slack**: #deployments - уведомления о deployment
- **GitHub**: Issues и Pull Requests
- **Email**: team@example.com

### Встречи

- **Daily Standup**: Каждый день 10:00 (15 минут)
- **Sprint Planning**: Понедельник, 14:00
- **Retrospective**: Пятница, 16:00
- **Code Review**: По мере необходимости

---

## 🎯 Best Practices

### 1. Пишите чистый код
- Код читается чаще, чем пишется
- Один уровень абстракции на функцию
- Функции должны делать одну вещь

### 2. Тестируйте
- Unit тесты для бизнес-логики
- Integration тесты для API
- Пирамида тестирования: 80% unit, 15% integration, 5% e2e

### 3. Документируйте
- Код должен быть самодокументируемым
- Комментарии для сложной логики
- Docstrings для API

### 4. Коммитьте часто
- Маленькие, атомарные коммиты
- Осмысленные commit messages
- Push в конце дня

### 5. Общайтесь
- Задавайте вопросы
- Делитесь знаниями
- Code review - это обучение

---

## ❓ FAQ

**Q: Как мне получить доступ к staging окружению?**
A: Обратитесь к DevOps team или Team Lead

**Q: Где найти логи production?**
A: В Sentry для ошибок, CloudWatch для всех логов

**Q: Как создать нового пользователя локально?**
A: `make superuser` или используйте `make test-data`

**Q: CI/CD падает, но локально всё работает**
A: Проверьте версии Python и зависимостей, запустите `make ci` локально

**Q: Нужно ли писать тесты для migration?**
A: Да, для data migrations обязательно

---

## 🎓 Обучение

### Для Junior разработчиков

1. Прочитайте всю документацию проекта
2. Пройдите Django Tutorial
3. Изучите наш стиль кода
4. Начните с simple issues (помечены "good first issue")
5. Участвуйте в code review

### Для Middle разработчиков

1. Mentor junior разработчиков
2. Проводите code review
3. Участвуйте в архитектурных решениях
4. Оптимизируйте производительность

### Для Senior разработчиков

1. Архитектурные решения
2. Mentoring команды
3. Code review сложных изменений
4. Техническое руководство

---

Добро пожаловать в команду! 🚀

Если у вас есть вопросы, не стесняйтесь спрашивать в Slack или создавайте issue.
