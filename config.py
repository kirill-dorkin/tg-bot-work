import os
from dotenv import load_dotenv

load_dotenv()

# Telegram Bot Token
TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN', '8258344231:AAH7jdTRZioOBQM-OCKnXLvZ0U3eeCujjlM')

# Jooble API
JOOBLE_API_KEY = os.getenv('JOOBLE_API_KEY', '59a0e022-eb45-4d73-802c-fe878ed01ab7')
JOOBLE_BASE_URL = 'https://api.jooble.com/api/v1'

# Redis
REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379')

# Bot settings
CACHE_TTL = 3600  # 1 hour
RESULTS_PER_PAGE = 10
MAX_RESULTS = 100 