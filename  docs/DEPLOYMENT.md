# 🚀 Руководство по развертыванию JobSearch Bot

Это руководство поможет вам развернуть JobSearch Bot на различных платформах и серверах.

## 📋 Предварительные требования

- Python 3.8 или выше
- Git
- Telegram Bot Token
- API ключ Jooble
- Доступ к серверу или хостингу

## 🏠 Локальное развертывание

### 1. Клонирование репозитория

```bash
git clone <repository-url>
cd jobsearch-bot
```

### 2. Создание виртуального окружения

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate     # Windows
```

### 3. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 4. Настройка переменных окружения

Создайте файл `.env` в корне проекта:

```env
TELEGRAM_TOKEN=your_telegram_bot_token
JOOBLE_API_KEY=your_jooble_api_key
REDIS_URL=redis://localhost:6379
```

### 5. Запуск бота

```bash
python run.py
# или
python bot.py
```

## ☁️ Развертывание на VPS/Сервере

### 1. Подключение к серверу

```bash
ssh user@your-server-ip
```

### 2. Обновление системы

```bash
sudo apt update && sudo apt upgrade -y
```

### 3. Установка Python и зависимостей

```bash
sudo apt install python3 python3-pip python3-venv git redis-server -y
```

### 4. Клонирование проекта

```bash
git clone <repository-url>
cd jobsearch-bot
```

### 5. Создание виртуального окружения

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 6. Настройка переменных окружения

```bash
nano .env
```

Добавьте ваши токены:

```env
TELEGRAM_TOKEN=your_telegram_bot_token
JOOBLE_API_KEY=your_jooble_api_key
REDIS_URL=redis://localhost:6379
```

### 7. Настройка Redis

```bash
sudo systemctl enable redis-server
sudo systemctl start redis-server
sudo systemctl status redis-server
```

### 8. Создание systemd сервиса

Создайте файл `/etc/systemd/system/jobsearch-bot.service`:

```ini
[Unit]
Description=JobSearch Bot
After=network.target

[Service]
Type=simple
User=your-username
WorkingDirectory=/path/to/jobsearch-bot
Environment=PATH=/path/to/jobsearch-bot/venv/bin
ExecStart=/path/to/jobsearch-bot/venv/bin/python run.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### 9. Запуск сервиса

```bash
sudo systemctl daemon-reload
sudo systemctl enable jobsearch-bot
sudo systemctl start jobsearch-bot
sudo systemctl status jobsearch-bot
```

### 10. Просмотр логов

```bash
sudo journalctl -u jobsearch-bot -f
```

## 🐳 Развертывание с Docker

### 1. Создание Dockerfile

Создайте файл `Dockerfile` в корне проекта:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Установка системных зависимостей
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Копирование файлов зависимостей
COPY requirements.txt .

# Установка Python зависимостей
RUN pip install --no-cache-dir -r requirements.txt

# Копирование исходного кода
COPY . .

# Создание пользователя для безопасности
RUN useradd --create-home --shell /bin/bash bot
RUN chown -R bot:bot /app
USER bot

# Открытие порта (если нужно)
EXPOSE 8000

# Команда запуска
CMD ["python", "run.py"]
```

### 2. Создание docker-compose.yml

```yaml
version: '3.8'

services:
  bot:
    build: .
    container_name: jobsearch-bot
    restart: unless-stopped
    environment:
      - TELEGRAM_TOKEN=${TELEGRAM_TOKEN}
      - JOOBLE_API_KEY=${JOOBLE_API_KEY}
      - REDIS_URL=redis://redis:6379
    depends_on:
      - redis
    volumes:
      - ./logs:/app/logs

  redis:
    image: redis:alpine
    container_name: jobsearch-bot-redis
    restart: unless-stopped
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

volumes:
  redis_data:
```

### 3. Запуск с Docker Compose

```bash
docker-compose up -d
```

### 4. Просмотр логов

```bash
docker-compose logs -f bot
```

## 🌐 Развертывание на Heroku

### 1. Установка Heroku CLI

```bash
# macOS
brew tap heroku/brew && brew install heroku

# Ubuntu/Debian
curl https://cli-assets.heroku.com/install.sh | sh
```

### 2. Вход в Heroku

```bash
heroku login
```

### 3. Создание приложения

```bash
heroku create your-jobsearch-bot
```

### 4. Настройка переменных окружения

```bash
heroku config:set TELEGRAM_TOKEN=your_telegram_bot_token
heroku config:set JOOBLE_API_KEY=your_jooble_api_key
```

### 5. Добавление Redis addon

```bash
heroku addons:create heroku-redis:hobby-dev
```

### 6. Деплой

```bash
git add .
git commit -m "Deploy to Heroku"
git push heroku main
```

### 7. Запуск

```bash
heroku ps:scale bot=1
```

## 🔧 Настройка Nginx (для VPS)

### 1. Установка Nginx

```bash
sudo apt install nginx -y
```

### 2. Создание конфигурации

Создайте файл `/etc/nginx/sites-available/jobsearch-bot`:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### 3. Активация сайта

```bash
sudo ln -s /etc/nginx/sites-available/jobsearch-bot /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

## 🔒 Настройка SSL (Let's Encrypt)

### 1. Установка Certbot

```bash
sudo apt install certbot python3-certbot-nginx -y
```

### 2. Получение SSL сертификата

```bash
sudo certbot --nginx -d your-domain.com
```

### 3. Автоматическое обновление

```bash
sudo crontab -e
```

Добавьте строку:

```
0 12 * * * /usr/bin/certbot renew --quiet
```

## 📊 Мониторинг и логирование

### 1. Настройка логирования

Бот автоматически создает логи в директории `logs/`. Для production рекомендуется настроить централизованное логирование.

### 2. Мониторинг с помощью systemd

```bash
# Статус сервиса
sudo systemctl status jobsearch-bot

# Просмотр логов
sudo journalctl -u jobsearch-bot -f

# Перезапуск сервиса
sudo systemctl restart jobsearch-bot
```

### 3. Мониторинг Redis

```bash
# Статус Redis
sudo systemctl status redis-server

# Подключение к Redis CLI
redis-cli ping
redis-cli info
```

## 🚨 Обновление бота

### 1. Остановка сервиса

```bash
sudo systemctl stop jobsearch-bot
```

### 2. Обновление кода

```bash
cd /path/to/jobsearch-bot
git pull origin main
```

### 3. Обновление зависимостей

```bash
source venv/bin/activate
pip install -r requirements.txt
```

### 4. Перезапуск сервиса

```bash
sudo systemctl start jobsearch-bot
sudo systemctl status jobsearch-bot
```

## 🔍 Устранение неполадок

### Бот не запускается

1. Проверьте логи:
```bash
sudo journalctl -u jobsearch-bot -f
```

2. Проверьте переменные окружения:
```bash
cat .env
```

3. Проверьте права доступа:
```bash
ls -la /path/to/jobsearch-bot
```

### Проблемы с Redis

1. Проверьте статус Redis:
```bash
sudo systemctl status redis-server
```

2. Проверьте подключение:
```bash
redis-cli ping
```

3. Перезапустите Redis:
```bash
sudo systemctl restart redis-server
```

### Проблемы с API

1. Проверьте валидность API ключей
2. Проверьте лимиты API
3. Проверьте доступность API Jooble

## 📈 Масштабирование

### Горизонтальное масштабирование

Для обработки большого количества пользователей:

1. Запустите несколько экземпляров бота
2. Используйте Redis для синхронизации
3. Настройте балансировщик нагрузки

### Вертикальное масштабирование

1. Увеличьте ресурсы сервера
2. Оптимизируйте код
3. Настройте кэширование

## 🔐 Безопасность

### 1. Firewall

```bash
sudo ufw enable
sudo ufw allow ssh
sudo ufw allow 80
sudo ufw allow 443
```

### 2. Обновления безопасности

```bash
sudo apt update && sudo apt upgrade -y
```

### 3. Мониторинг безопасности

```bash
# Просмотр активных соединений
sudo netstat -tulpn

# Просмотр логов аутентификации
sudo tail -f /var/log/auth.log
```

## 📞 Поддержка

При возникновении проблем:

1. Проверьте логи бота
2. Проверьте документацию
3. Создайте issue в репозитории
4. Обратитесь в поддержку

---

**Удачного развертывания! 🚀** 