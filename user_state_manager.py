"""
Улучшенное управление состояниями пользователей
"""
import logging
import time
from typing import Dict, Any, Optional
from enum import Enum
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


class UserAction(Enum):
    """Возможные действия пользователя"""
    WAITING_KEYWORDS = "waiting_keywords"
    WAITING_LOCATION = "waiting_location"
    WAITING_SALARY = "waiting_salary"
    BROWSING_JOBS = "browsing_jobs"
    VIEWING_JOB = "viewing_job"
    IN_FAVORITES = "in_favorites"
    IN_HISTORY = "in_history"
    IN_SETTINGS = "in_settings"
    IDLE = "idle"


@dataclass
class UserState:
    """Состояние пользователя"""
    user_id: int
    action: UserAction = UserAction.IDLE
    context: Dict[str, Any] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)
    session_start: float = field(default_factory=time.time)
    
    def update(self, action: UserAction = None, **context_updates):
        """Обновить состояние пользователя"""
        if action:
            self.action = action
        
        self.context.update(context_updates)
        self.timestamp = time.time()
    
    def clear_context(self, keys: Optional[list] = None):
        """Очистить контекст (полностью или по ключам)"""
        if keys:
            for key in keys:
                self.context.pop(key, None)
        else:
            self.context.clear()
    
    def is_expired(self, timeout: int = 1800) -> bool:
        """Проверить, истекло ли время состояния (по умолчанию 30 минут)"""
        return time.time() - self.timestamp > timeout
    
    def get_session_duration(self) -> float:
        """Получить длительность сессии в секундах"""
        return time.time() - self.session_start


class UserStateManager:
    """Менеджер состояний пользователей"""
    
    def __init__(self):
        self.states: Dict[int, UserState] = {}
        self.cleanup_interval = 300  # 5 минут
        self.last_cleanup = time.time()
    
    def get_state(self, user_id: int) -> UserState:
        """Получить состояние пользователя"""
        if user_id not in self.states:
            self.states[user_id] = UserState(user_id=user_id)
        
        return self.states[user_id]
    
    def update_state(self, user_id: int, action: UserAction = None, **context):
        """Обновить состояние пользователя"""
        state = self.get_state(user_id)
        state.update(action, **context)
        
        # Периодическая очистка
        self._periodic_cleanup()
        
        logger.debug(f"Состояние пользователя {user_id} обновлено: {action}")
    
    def clear_state(self, user_id: int, context_keys: Optional[list] = None):
        """Очистить состояние пользователя"""
        if user_id in self.states:
            if context_keys:
                self.states[user_id].clear_context(context_keys)
            else:
                self.states[user_id] = UserState(user_id=user_id)
        
        logger.debug(f"Состояние пользователя {user_id} очищено")
    
    def set_waiting_input(self, user_id: int, action: UserAction, **context):
        """Установить состояние ожидания ввода"""
        self.update_state(user_id, action, **context)
    
    def is_waiting_input(self, user_id: int) -> bool:
        """Проверить, ожидает ли пользователь ввода"""
        state = self.get_state(user_id)
        return state.action in [
            UserAction.WAITING_KEYWORDS,
            UserAction.WAITING_LOCATION,
            UserAction.WAITING_SALARY
        ]
    
    def get_waiting_action(self, user_id: int) -> Optional[UserAction]:
        """Получить действие, которое ожидает пользователь"""
        state = self.get_state(user_id)
        if self.is_waiting_input(user_id):
            return state.action
        return None
    
    def set_browsing_jobs(self, user_id: int, jobs: list, current_page: int = 0, **context):
        """Установить состояние просмотра вакансий"""
        self.update_state(
            user_id, 
            UserAction.BROWSING_JOBS,
            jobs=jobs,
            current_page=current_page,
            total_jobs=len(jobs),
            **context
        )
    
    def get_current_jobs(self, user_id: int) -> Optional[list]:
        """Получить текущие вакансии пользователя"""
        state = self.get_state(user_id)
        return state.context.get('jobs')
    
    def get_current_page(self, user_id: int) -> int:
        """Получить текущую страницу пользователя"""
        state = self.get_state(user_id)
        return state.context.get('current_page', 0)
    
    def update_page(self, user_id: int, page: int):
        """Обновить текущую страницу"""
        self.update_state(user_id, current_page=page)
    
    def set_viewing_job(self, user_id: int, job_id: str, job_data: dict):
        """Установить состояние просмотра конкретной вакансии"""
        self.update_state(
            user_id,
            UserAction.VIEWING_JOB,
            current_job_id=job_id,
            current_job_data=job_data
        )
    
    def get_current_job(self, user_id: int) -> Optional[dict]:
        """Получить текущую просматриваемую вакансию"""
        state = self.get_state(user_id)
        if state.action == UserAction.VIEWING_JOB:
            return {
                'id': state.context.get('current_job_id'),
                'data': state.context.get('current_job_data')
            }
        return None
    
    def get_user_analytics(self, user_id: int) -> dict:
        """Получить аналитику пользователя"""
        state = self.get_state(user_id)
        
        return {
            'session_duration': state.get_session_duration(),
            'current_action': state.action.value,
            'last_activity': time.time() - state.timestamp,
            'context_size': len(state.context),
            'is_active': not state.is_expired(300)  # 5 минут
        }
    
    def get_active_users_count(self) -> int:
        """Получить количество активных пользователей"""
        active_count = 0
        for state in self.states.values():
            if not state.is_expired(300):  # 5 минут
                active_count += 1
        return active_count
    
    def _periodic_cleanup(self):
        """Периодическая очистка устаревших состояний"""
        current_time = time.time()
        
        if current_time - self.last_cleanup > self.cleanup_interval:
            expired_users = []
            
            for user_id, state in self.states.items():
                if state.is_expired(1800):  # 30 минут
                    expired_users.append(user_id)
            
            for user_id in expired_users:
                del self.states[user_id]
                logger.debug(f"Удалено устаревшее состояние пользователя {user_id}")
            
            self.last_cleanup = current_time
            
            if expired_users:
                logger.info(f"Очищено {len(expired_users)} устаревших состояний")
    
    def force_cleanup(self):
        """Принудительная очистка всех устаревших состояний"""
        self.last_cleanup = 0
        self._periodic_cleanup()
    
    def get_system_stats(self) -> dict:
        """Получить системную статистику"""
        total_users = len(self.states)
        active_users = self.get_active_users_count()
        
        actions_stats = {}
        for state in self.states.values():
            action = state.action.value
            actions_stats[action] = actions_stats.get(action, 0) + 1
        
        return {
            'total_users': total_users,
            'active_users': active_users,
            'actions_distribution': actions_stats,
            'memory_usage_mb': self._estimate_memory_usage()
        }
    
    def _estimate_memory_usage(self) -> float:
        """Примерная оценка использования памяти в МБ"""
        import sys
        
        total_size = 0
        for state in self.states.values():
            total_size += sys.getsizeof(state)
            total_size += sys.getsizeof(state.context)
            for key, value in state.context.items():
                total_size += sys.getsizeof(key) + sys.getsizeof(value)
        
        return total_size / 1024 / 1024  # Конвертируем в МБ


# Глобальный экземпляр менеджера состояний
user_state_manager = UserStateManager()


# Декораторы для упрощения работы с состояниями
def require_input(action: UserAction):
    """Декоратор для функций, требующих ввода пользователя"""
    def decorator(func):
        async def wrapper(self, update, context, *args, **kwargs):
            user_id = update.effective_user.id
            user_state_manager.set_waiting_input(user_id, action)
            return await func(self, update, context, *args, **kwargs)
        return wrapper
    return decorator


def clear_state_after(func):
    """Декоратор для очистки состояния после выполнения функции"""
    async def wrapper(self, update, context, *args, **kwargs):
        try:
            result = await func(self, update, context, *args, **kwargs)
            user_id = update.effective_user.id
            user_state_manager.clear_state(user_id)
            return result
        except Exception as e:
            logger.error(f"Ошибка в {func.__name__}: {e}")
            raise
    return wrapper


def track_action(action: UserAction):
    """Декоратор для отслеживания действий пользователя"""
    def decorator(func):
        async def wrapper(self, update, context, *args, **kwargs):
            user_id = update.effective_user.id
            user_state_manager.update_state(user_id, action)
            return await func(self, update, context, *args, **kwargs)
        return wrapper
    return decorator