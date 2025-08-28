#!/bin/bash

# JobSearch Bot - Скрипт быстрого запуска
# Автор: AI Assistant
# Версия: 1.0

echo "🚀 Запуск JobSearch Bot..."
echo "================================"

# Проверяем наличие Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 не найден. Установите Python 3.8+"
    exit 1
fi

# Проверяем версию Python
PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
REQUIRED_VERSION="3.8"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo "❌ Требуется Python 3.8+, текущая версия: $PYTHON_VERSION"
    exit 1
fi

echo "✅ Python $PYTHON_VERSION найден"

# Проверяем наличие виртуального окружения
if [ ! -d "venv" ]; then
    echo "📦 Создание виртуального окружения..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "❌ Ошибка создания виртуального окружения"
        exit 1
    fi
    echo "✅ Виртуальное окружение создано"
else
    echo "✅ Виртуальное окружение найдено"
fi

# Активируем виртуальное окружение
echo "🔧 Активация виртуального окружения..."
source venv/bin/activate

# Проверяем установленные зависимости
if [ ! -f "venv/lib/python*/site-packages/telegram" ]; then
    echo "📥 Установка зависимостей..."
    pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "❌ Ошибка установки зависимостей"
        exit 1
    fi
    echo "✅ Зависимости установлены"
else
    echo "✅ Зависимости уже установлены"
fi

# Проверяем наличие файла конфигурации
if [ ! -f ".env" ]; then
    echo "⚠️  Файл .env не найден"
    echo "📝 Создание файла конфигурации..."
    
    cat > .env << EOF
# JobSearch Bot Configuration
TELEGRAM_TOKEN=your_telegram_bot_token_here
JOOBLE_API_KEY=your_jooble_api_key_here
REDIS_URL=redis://localhost:6379
EOF
    
    echo "✅ Файл .env создан"
    echo "⚠️  Не забудьте указать ваши токены в файле .env"
    echo "   - TELEGRAM_TOKEN: токен вашего Telegram бота"
    echo "   - JOOBLE_API_KEY: ключ API Jooble"
    echo ""
    echo "После настройки токенов запустите скрипт снова"
    exit 1
fi

# Проверяем токены
source .env
if [ "$TELEGRAM_TOKEN" = "your_telegram_bot_token_here" ] || [ "$JOOBLE_API_KEY" = "your_jooble_api_key_here" ]; then
    echo "❌ Токены не настроены в файле .env"
    echo "Отредактируйте файл .env и укажите ваши токены"
    exit 1
fi

echo "✅ Конфигурация проверена"

# Создаем директорию для логов
mkdir -p logs

# Запускаем бота
echo "🚀 Запуск бота..."
echo "Для остановки нажмите Ctrl+C"
echo "================================"

python3 run.py

# Деактивируем виртуальное окружение при выходе
deactivate
echo ""
echo "👋 Бот остановлен" 