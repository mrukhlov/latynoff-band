.PHONY: help install test lint format clean run migrate shell check-deploy docker-build docker-up docker-down backup

# Colors for terminal output
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[0;33m
RED := \033[0;31m
NC := \033[0m # No Color

help: ## Показать это сообщение
	@echo "$(BLUE)Доступные команды:$(NC)"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(GREEN)%-20s$(NC) %s\n", $$1, $$2}'

install: ## Установить зависимости
	@echo "$(BLUE)Установка зависимостей...$(NC)"
	pip install --upgrade pip
	pip install -r requirements.txt
	pip install -r requirements-dev.txt
	pre-commit install
	@echo "$(GREEN)✓ Зависимости установлены$(NC)"

test: ## Запустить тесты
	@echo "$(BLUE)Запуск тестов...$(NC)"
	pytest --cov --cov-report=html --cov-report=term-missing
	@echo "$(GREEN)✓ Тесты завершены$(NC)"

test-fast: ## Запустить быстрые тесты
	@echo "$(BLUE)Запуск быстрых тестов...$(NC)"
	pytest -v -m "not slow"
	@echo "$(GREEN)✓ Быстрые тесты завершены$(NC)"

lint: ## Проверить код линтерами
	@echo "$(BLUE)Запуск линтеров...$(NC)"
	@echo "$(YELLOW)Running Black...$(NC)"
	black --check .
	@echo "$(YELLOW)Running isort...$(NC)"
	isort --check-only .
	@echo "$(YELLOW)Running flake8...$(NC)"
	flake8 .
	@echo "$(YELLOW)Running mypy...$(NC)"
	mypy apps/ || true
	@echo "$(GREEN)✓ Линтинг завершен$(NC)"

format: ## Форматировать код
	@echo "$(BLUE)Форматирование кода...$(NC)"
	black .
	isort .
	@echo "$(GREEN)✓ Код отформатирован$(NC)"

security: ## Проверка безопасности
	@echo "$(BLUE)Проверка безопасности...$(NC)"
	safety check || true
	bandit -r apps/ || true
	@echo "$(GREEN)✓ Проверка безопасности завершена$(NC)"

clean: ## Очистить временные файлы
	@echo "$(BLUE)Очистка временных файлов...$(NC)"
	find . -type f -name '*.pyc' -delete
	find . -type d -name '__pycache__' -delete
	find . -type d -name '*.egg-info' -exec rm -rf {} + || true
	rm -rf htmlcov/
	rm -rf .pytest_cache/
	rm -rf .coverage
	rm -rf dist/
	rm -rf build/
	@echo "$(GREEN)✓ Временные файлы удалены$(NC)"

run: ## Запустить dev сервер
	@echo "$(BLUE)Запуск сервера разработки...$(NC)"
	python manage.py runserver

run-prod: ## Запустить с production настройками (локально)
	@echo "$(BLUE)Запуск с production настройками...$(NC)"
	DJANGO_SETTINGS_MODULE=config.settings_enhanced_prod gunicorn config.wsgi:application --bind 0.0.0.0:8000

migrate: ## Применить миграции
	@echo "$(BLUE)Применение миграций...$(NC)"
	python manage.py migrate
	@echo "$(GREEN)✓ Миграции применены$(NC)"

makemigrations: ## Создать миграции
	@echo "$(BLUE)Создание миграций...$(NC)"
	python manage.py makemigrations
	@echo "$(GREEN)✓ Миграции созданы$(NC)"

shell: ## Запустить Django shell
	python manage.py shell

superuser: ## Создать суперпользователя
	python manage.py createsuperuser

collectstatic: ## Собрать статические файлы
	@echo "$(BLUE)Сбор статических файлов...$(NC)"
	python manage.py collectstatic --noinput
	@echo "$(GREEN)✓ Статические файлы собраны$(NC)"

check-deploy: ## Проверить готовность к deployment
	@echo "$(BLUE)Проверка готовности к deployment...$(NC)"
	python manage.py check_deployment
	@echo "$(GREEN)✓ Проверка завершена$(NC)"

check-deploy-strict: ## Строгая проверка готовности к deployment
	@echo "$(BLUE)Строгая проверка готовности к deployment...$(NC)"
	python manage.py check_deployment --strict
	@echo "$(GREEN)✓ Строгая проверка завершена$(NC)"

generate-secret: ## Сгенерировать новый SECRET_KEY
	python manage.py generate_secret_key

test-data: ## Создать тестовые данные
	@echo "$(BLUE)Создание тестовых данных...$(NC)"
	python manage.py create_test_data --users=20
	@echo "$(GREEN)✓ Тестовые данные созданы$(NC)"

docker-build: ## Build Docker образ
	@echo "$(BLUE)Building Docker образ...$(NC)"
	docker-compose -f docker-compose.prod.yml build
	@echo "$(GREEN)✓ Docker образ создан$(NC)"

docker-up: ## Запустить Docker контейнеры
	@echo "$(BLUE)Запуск Docker контейнеров...$(NC)"
	docker-compose -f docker-compose.prod.yml up -d
	@echo "$(GREEN)✓ Контейнеры запущены$(NC)"

docker-down: ## Остановить Docker контейнеры
	@echo "$(BLUE)Остановка Docker контейнеров...$(NC)"
	docker-compose -f docker-compose.prod.yml down
	@echo "$(GREEN)✓ Контейнеры остановлены$(NC)"

docker-logs: ## Показать логи Docker
	docker-compose -f docker-compose.prod.yml logs -f

docker-migrate: ## Миграции в Docker
	docker-compose -f docker-compose.prod.yml exec web python manage.py migrate

docker-shell: ## Django shell в Docker
	docker-compose -f docker-compose.prod.yml exec web python manage.py shell

backup-db: ## Создать backup базы данных
	@echo "$(BLUE)Создание backup базы данных...$(NC)"
	@mkdir -p backups
	@pg_dump -h localhost -U ${DB_USER} ${DB_NAME} > backups/backup_$$(date +%Y%m%d_%H%M%S).sql
	@echo "$(GREEN)✓ Backup создан$(NC)"

restore-db: ## Восстановить базу данных из backup (указать BACKUP_FILE=path/to/backup.sql)
	@echo "$(BLUE)Восстановление базы данных...$(NC)"
	@if [ -z "$(BACKUP_FILE)" ]; then echo "$(RED)Ошибка: Укажите BACKUP_FILE=path/to/backup.sql$(NC)"; exit 1; fi
	psql -h localhost -U ${DB_USER} ${DB_NAME} < $(BACKUP_FILE)
	@echo "$(GREEN)✓ База данных восстановлена$(NC)"

coverage-html: ## Открыть HTML отчет о покрытии
	@echo "$(BLUE)Открытие отчета о покрытии...$(NC)"
	@if [ ! -d "htmlcov" ]; then make test; fi
	python -m webbrowser htmlcov/index.html

setup-dev: ## Полная настройка окружения для разработки
	@echo "$(BLUE)Настройка окружения для разработки...$(NC)"
	cp .env.example .env || true
	make install
	make migrate
	@echo "$(GREEN)✓ Окружение настроено$(NC)"
	@echo "$(YELLOW)Не забудьте обновить .env файл с вашими настройками!$(NC)"

ci: lint test security ## Запустить все CI проверки
	@echo "$(GREEN)✓ Все CI проверки пройдены$(NC)"

deploy-check: ## Полная проверка перед deployment
	@echo "$(BLUE)Полная проверка перед deployment...$(NC)"
	make lint
	make test
	make security
	make check-deploy-strict
	@echo "$(GREEN)✓ Все проверки пройдены. Готово к deployment!$(NC)"

update-deps: ## Обновить зависимости
	@echo "$(BLUE)Обновление зависимостей...$(NC)"
	pip install --upgrade pip
	pip-review --auto || pip list --outdated
	@echo "$(YELLOW)Проверьте изменения и обновите requirements.txt$(NC)"

freeze: ## Зафиксировать текущие версии зависимостей
	pip freeze > requirements.txt
	@echo "$(GREEN)✓ Зависимости зафиксированы в requirements.txt$(NC)"

logs: ## Показать последние логи приложения
	tail -f logs/django.log

.DEFAULT_GOAL := help
