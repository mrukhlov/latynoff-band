#!/bin/bash

# Цвета для вывода
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  Настройка окружения для разработки${NC}"
echo -e "${BLUE}========================================${NC}\n"

# Проверка Python версии
echo -e "${BLUE}Проверка версии Python...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Python 3 не найден. Установите Python 3.9 или выше.${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
echo -e "${GREEN}✓ Python версия: $PYTHON_VERSION${NC}\n"

# Создание виртуального окружения
echo -e "${BLUE}Создание виртуального окружения...${NC}"
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✓ Виртуальное окружение создано${NC}\n"
else
    echo -e "${YELLOW}! Виртуальное окружение уже существует${NC}\n"
fi

# Активация виртуального окружения
echo -e "${BLUE}Активация виртуального окружения...${NC}"
source venv/bin/activate
echo -e "${GREEN}✓ Виртуальное окружение активировано${NC}\n"

# Обновление pip
echo -e "${BLUE}Обновление pip...${NC}"
pip install --upgrade pip > /dev/null
echo -e "${GREEN}✓ pip обновлен${NC}\n"

# Установка зависимостей
echo -e "${BLUE}Установка зависимостей...${NC}"
pip install -r requirements.txt > /dev/null
pip install -r requirements-dev.txt > /dev/null
echo -e "${GREEN}✓ Зависимости установлены${NC}\n"

# Копирование .env файла
echo -e "${BLUE}Настройка переменных окружения...${NC}"
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo -e "${GREEN}✓ Файл .env создан${NC}"
    echo -e "${YELLOW}! Не забудьте обновить .env с вашими настройками${NC}\n"
else
    echo -e "${YELLOW}! Файл .env уже существует${NC}\n"
fi

# Установка pre-commit hooks
echo -e "${BLUE}Установка pre-commit hooks...${NC}"
pre-commit install > /dev/null
echo -e "${GREEN}✓ Pre-commit hooks установлены${NC}\n"

# Создание необходимых директорий
echo -e "${BLUE}Создание необходимых директорий...${NC}"
mkdir -p logs backups media staticfiles
echo -e "${GREEN}✓ Директории созданы${NC}\n"

# Миграции базы данных
echo -e "${BLUE}Применение миграций базы данных...${NC}"
python manage.py migrate
echo -e "${GREEN}✓ Миграции применены${NC}\n"

# Создание суперпользователя (опционально)
echo -e "${YELLOW}Хотите создать суперпользователя? (y/n)${NC}"
read -r create_superuser
if [ "$create_superuser" = "y" ]; then
    python manage.py createsuperuser
fi

# Создание тестовых данных (опционально)
echo -e "${YELLOW}Хотите создать тестовые данные? (y/n)${NC}"
read -r create_test_data
if [ "$create_test_data" = "y" ]; then
    python manage.py create_test_data --users=10
    echo -e "${GREEN}✓ Тестовые данные созданы${NC}\n"
fi

# Завершение
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  Настройка завершена успешно!${NC}"
echo -e "${GREEN}========================================${NC}\n"

echo -e "${BLUE}Следующие шаги:${NC}"
echo -e "  1. Активируйте виртуальное окружение: ${YELLOW}source venv/bin/activate${NC}"
echo -e "  2. Обновите файл .env с вашими настройками"
echo -e "  3. Запустите сервер: ${YELLOW}make run${NC} или ${YELLOW}python manage.py runserver${NC}"
echo -e "  4. Откройте браузер: ${YELLOW}http://localhost:8000${NC}\n"

echo -e "${BLUE}Полезные команды:${NC}"
echo -e "  ${YELLOW}make help${NC}        - Показать все доступные команды"
echo -e "  ${YELLOW}make test${NC}        - Запустить тесты"
echo -e "  ${YELLOW}make lint${NC}        - Проверить код линтерами"
echo -e "  ${YELLOW}make format${NC}      - Отформатировать код\n"
