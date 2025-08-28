import json
from typing import Dict, Optional, Any
from loguru import logger
from cache_manager import CacheManager


class UserManager:
    def __init__(self):
        self.cache = CacheManager()

    def get_user_profile(self, user_id: int) -> Dict[str, Any]:
        """Получение профиля пользователя"""
        profile = self.cache.get("user_profile", user_id=user_id)
        if not profile:
            # Создаем профиль по умолчанию
            profile = {
                "user_id": user_id,
                "keywords": "",
                "location": "",
                "salary_min": None,
                "salary_max": None,
                "experience": None,
                "employment_type": None,
                "remote": None,
                "notifications": True,
                "language": "ru"
            }
            self.save_user_profile(user_id, profile)
        return profile

    def save_user_profile(self, user_id: int, profile: Dict[str, Any]) -> bool:
        """Сохранение профиля пользователя"""
        try:
            return self.cache.set("user_profile", profile, user_id=user_id)
        except Exception as e:
            logger.error(f"Error saving user profile: {e}")
            return False

    def update_user_profile(self, user_id: int, **kwargs) -> bool:
        """Обновление профиля пользователя"""
        try:
            profile = self.get_user_profile(user_id)
            profile.update(kwargs)
            return self.save_user_profile(user_id, profile)
        except Exception as e:
            logger.error(f"Error updating user profile: {e}")
            return False

    def get_user_search_history(self, user_id: int) -> list:
        """Получение истории поиска пользователя"""
        history = self.cache.get("search_history", user_id=user_id)
        return history or []

    def add_search_to_history(self, user_id: int, search_params: Dict[str, Any]) -> bool:
        """Добавление поиска в историю"""
        try:
            history = self.get_user_search_history(user_id)
            # Добавляем новый поиск в начало
            history.insert(0, {
                "params": search_params,
                "timestamp": str(datetime.now())
            })
            # Ограничиваем историю 20 последними поисками
            history = history[:20]
            return self.cache.set("search_history", history, user_id=user_id)
        except Exception as e:
            logger.error(f"Error adding search to history: {e}")
            return False

    def get_user_favorites(self, user_id: int) -> list:
        """Получение избранных вакансий пользователя"""
        favorites = self.cache.get("user_favorites", user_id=user_id)
        return favorites or []

    def add_to_favorites(self, user_id: int, job_id: str, job_data: Dict[str, Any]) -> bool:
        """Добавление вакансии в избранное"""
        try:
            favorites = self.get_user_favorites(user_id)
            # Проверяем, не добавлена ли уже эта вакансия
            if not any(fav.get("job_id") == job_id for fav in favorites):
                favorites.append({
                    "job_id": job_id,
                    "job_data": job_data,
                    "added_at": str(datetime.now())
                })
                return self.cache.set("user_favorites", favorites, user_id=user_id)
            return True
        except Exception as e:
            logger.error(f"Error adding to favorites: {e}")
            return False

    def remove_from_favorites(self, user_id: int, job_id: str) -> bool:
        """Удаление вакансии из избранного"""
        try:
            favorites = self.get_user_favorites(user_id)
            favorites = [fav for fav in favorites if fav.get("job_id") != job_id]
            return self.cache.set("user_favorites", favorites, user_id=user_id)
        except Exception as e:
            logger.error(f"Error removing from favorites: {e}")
            return False

    def clear_user_data(self, user_id: int) -> bool:
        """Очистка всех данных пользователя"""
        try:
            self.cache.delete("user_profile", user_id=user_id)
            self.cache.delete("search_history", user_id=user_id)
            self.cache.delete("user_favorites", user_id=user_id)
            return True
        except Exception as e:
            logger.error(f"Error clearing user data: {e}")
            return False


# Импорт datetime для работы с временными метками
from datetime import datetime 