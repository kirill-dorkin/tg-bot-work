import json
import redis
from typing import Optional, Any
from loguru import logger
from config import REDIS_URL, CACHE_TTL


class CacheManager:
    def __init__(self):
        try:
            self.redis_client = redis.from_url(REDIS_URL)
            self.redis_client.ping()
            logger.info("Redis connection established")
        except Exception as e:
            logger.warning(f"Redis connection failed: {e}. Using in-memory cache.")
            self.redis_client = None
            self.memory_cache = {}

    def _generate_key(self, prefix: str, **kwargs) -> str:
        """Генерация ключа для кэша"""
        key_parts = [prefix]
        for k, v in sorted(kwargs.items()):
            if v is not None:
                key_parts.append(f"{k}:{v}")
        return ":".join(key_parts)

    def get(self, prefix: str, **kwargs) -> Optional[Any]:
        """Получение данных из кэша"""
        try:
            if self.redis_client:
                key = self._generate_key(prefix, **kwargs)
                data = self.redis_client.get(key)
                if data:
                    return json.loads(data)
            else:
                key = self._generate_key(prefix, **kwargs)
                return self.memory_cache.get(key)
        except Exception as e:
            logger.error(f"Error getting from cache: {e}")
        return None

    def set(self, prefix: str, value: Any, ttl: int = None, **kwargs) -> bool:
        """Сохранение данных в кэш"""
        try:
            if self.redis_client:
                key = self._generate_key(prefix, **kwargs)
                ttl = ttl or CACHE_TTL
                return self.redis_client.setex(
                    key, 
                    ttl, 
                    json.dumps(value, ensure_ascii=False)
                )
            else:
                key = self._generate_key(prefix, **kwargs)
                self.memory_cache[key] = value
                return True
        except Exception as e:
            logger.error(f"Error setting cache: {e}")
            return False

    def delete(self, prefix: str, **kwargs) -> bool:
        """Удаление данных из кэша"""
        try:
            if self.redis_client:
                key = self._generate_key(prefix, **kwargs)
                return bool(self.redis_client.delete(key))
            else:
                key = self._generate_key(prefix, **kwargs)
                if key in self.memory_cache:
                    del self.memory_cache[key]
                    return True
                return False
        except Exception as e:
            logger.error(f"Error deleting from cache: {e}")
            return False

    def clear_all(self) -> bool:
        """Очистка всего кэша"""
        try:
            if self.redis_client:
                self.redis_client.flushdb()
            else:
                self.memory_cache.clear()
            return True
        except Exception as e:
            logger.error(f"Error clearing cache: {e}")
            return False 