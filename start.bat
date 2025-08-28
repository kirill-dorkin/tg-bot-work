@echo off
chcp 65001 >nul
title JobSearch Bot - Запуск

echo 🚀 Запуск JobSearch Bot...
echo ================================

REM Проверяем наличие Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python не найден. Установите Python 3.8+
    pause
    exit /b 1
)

echo ✅ Python найден

REM Проверяем наличие виртуального окружения
if not exist "venv" (
    echo 📦 Создание виртуального окружения...
    python -m venv venv
    if errorlevel 1 (
        echo ❌ Ошибка создания виртуального окружения
        pause
        exit /b 1
    )
    echo ✅ Виртуальное окружение создано
) else (
    echo ✅ Виртуальное окружение найдено
)

REM Активируем виртуальное окружение
echo 🔧 Активация виртуального окружения...
call venv\Scripts\activate.bat

REM Проверяем установленные зависимости
if not exist "venv\Lib\site-packages\telegram" (
    echo 📥 Установка зависимостей...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ❌ Ошибка установки зависимостей
        pause
        exit /b 1
    )
    echo ✅ Зависимости установлены
) else (
    echo ✅ Зависимости уже установлены
)

REM Проверяем наличие файла конфигурации
if not exist ".env" (
    echo ⚠️  Файл .env не найден
    echo 📝 Создание файла конфигурации...
    
    (
        echo # JobSearch Bot Configuration
        echo TELEGRAM_TOKEN=your_telegram_bot_token_here
        echo JOOBLE_API_KEY=your_jooble_api_key_here
        echo REDIS_URL=redis://localhost:6379
    ) > .env
    
    echo ✅ Файл .env создан
    echo ⚠️  Не забудьте указать ваши токены в файле .env
    echo    - TELEGRAM_TOKEN: токен вашего Telegram бота
    echo    - JOOBLE_API_KEY: ключ API Jooble
    echo.
    echo После настройки токенов запустите скрипт снова
    pause
    exit /b 1
)

echo ✅ Конфигурация проверена

REM Создаем директорию для логов
if not exist "logs" mkdir logs

REM Запускаем бота
echo 🚀 Запуск бота...
echo Для остановки нажмите Ctrl+C
echo ================================

python run.py

REM Деактивируем виртуальное окружение при выходе
call venv\Scripts\deactivate.bat
echo.
echo 👋 Бот остановлен
pause 