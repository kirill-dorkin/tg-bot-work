"""
Улучшенная система обработки ошибок для Telegram бота
"""
import logging
import traceback
import asyncio
from typing import Optional, Dict, Any
from datetime import datetime
from functools import wraps

from telegram import Update
from telegram.ext import ContextTypes
from telegram.error import TelegramError, BadRequest, Forbidden, NetworkError, RetryAfter
from telegram.constants import ParseMode

from keyboards import get_main_menu_keyboard

logger = logging.getLogger(__name__)


class ErrorTracker:
    """Отслеживание ошибок"""
    
    def __init__(self):
        self.error_count = {}
        self.user_errors = {}
        self.last_errors = []
        self.max_last_errors = 100
    
    def log_error(self, error_type: str, user_id: Optional[int] = None, details: Optional[str] = None):
        """Логирование ошибки"""
        # Общая статистика
        self.error_count[error_type] = self.error_count.get(error_type, 0) + 1
        
        # Пользовательские ошибки
        if user_id:
            if user_id not in self.user_errors:
                self.user_errors[user_id] = {}
            self.user_errors[user_id][error_type] = self.user_errors[user_id].get(error_type, 0) + 1
        
        # Последние ошибки
        error_entry = {
            'type': error_type,
            'user_id': user_id,
            'details': details,
            'timestamp': datetime.now().isoformat()
        }
        
        self.last_errors.append(error_entry)
        if len(self.last_errors) > self.max_last_errors:
            self.last_errors.pop(0)
        
        logger.error(f"Ошибка {error_type}: {details} (пользователь: {user_id})")
    
    def get_stats(self) -> Dict[str, Any]:
        """Получить статистику ошибок"""
        return {
            'total_errors': sum(self.error_count.values()),
            'error_types': self.error_count.copy(),
            'users_with_errors': len(self.user_errors),
            'recent_errors': self.last_errors[-10:] if self.last_errors else []
        }
    
    def get_user_error_count(self, user_id: int) -> int:
        """Получить количество ошибок пользователя"""
        return sum(self.user_errors.get(user_id, {}).values())


# Глобальный трекер ошибок
error_tracker = ErrorTracker()


class BotErrorHandler:
    """Обработчик ошибок бота"""
    
    @staticmethod
    async def handle_telegram_error(update: Update, context: ContextTypes.DEFAULT_TYPE, error: TelegramError):
        """Обработка Telegram ошибок"""
        user_id = update.effective_user.id if update.effective_user else None
        
        if isinstance(error, BadRequest):
            await BotErrorHandler._handle_bad_request(update, context, error)
        elif isinstance(error, Forbidden):
            await BotErrorHandler._handle_forbidden(update, context, error)
        elif isinstance(error, NetworkError):
            await BotErrorHandler._handle_network_error(update, context, error)
        elif isinstance(error, RetryAfter):
            await BotErrorHandler._handle_retry_after(update, context, error)
        else:
            await BotErrorHandler._handle_generic_telegram_error(update, context, error)
        
        error_tracker.log_error('telegram_error', user_id, str(error))
    
    @staticmethod
    async def _handle_bad_request(update: Update, context: ContextTypes.DEFAULT_TYPE, error: BadRequest):
        """Обработка BadRequest ошибок"""
        logger.warning(f"BadRequest ошибка: {error}")
        
        # Если это ошибка редактирования сообщения
        if "message is not modified" in str(error).lower():
            return  # Игнорируем, это не критично
        
        if "message to edit not found" in str(error).lower():
            # Отправляем новое сообщение вместо редактирования
            try:
                await update.effective_chat.send_message(
                    "⚠️ Произошла ошибка интерфейса. Попробуйте еще раз.",
                    reply_markup=get_main_menu_keyboard()
                )
            except Exception:
                pass
    
    @staticmethod
    async def _handle_forbidden(update: Update, context: ContextTypes.DEFAULT_TYPE, error: Forbidden):
        """Обработка Forbidden ошибок"""
        logger.warning(f"Forbidden ошибка: {error}")
        # Пользователь заблокировал бота - ничего не делаем
    
    @staticmethod
    async def _handle_network_error(update: Update, context: ContextTypes.DEFAULT_TYPE, error: NetworkError):
        """Обработка сетевых ошибок"""
        logger.error(f"Сетевая ошибка: {error}")
        
        try:
            await update.effective_chat.send_message(
                "🌐 Проблемы с сетью. Попробуйте через несколько секунд.",
                reply_markup=get_main_menu_keyboard()
            )
        except Exception:
            pass
    
    @staticmethod
    async def _handle_retry_after(update: Update, context: ContextTypes.DEFAULT_TYPE, error: RetryAfter):
        """Обработка ошибок превышения лимита"""
        retry_after = error.retry_after
        logger.warning(f"Превышен лимит запросов. Ожидание {retry_after} секунд")
        
        try:
            await update.effective_chat.send_message(
                f"⏱ Слишком много запросов. Подождите {retry_after} секунд.",
                reply_markup=get_main_menu_keyboard()
            )
        except Exception:
            pass
    
    @staticmethod
    async def _handle_generic_telegram_error(update: Update, context: ContextTypes.DEFAULT_TYPE, error: TelegramError):
        """Обработка общих Telegram ошибок"""
        logger.error(f"Telegram ошибка: {error}")
        
        try:
            await update.effective_chat.send_message(
                "❌ Произошла ошибка Telegram. Попробуйте позже.",
                reply_markup=get_main_menu_keyboard()
            )
        except Exception:
            pass
    
    @staticmethod
    async def handle_application_error(update: Update, context: ContextTypes.DEFAULT_TYPE, error: Exception):
        """Обработка ошибок приложения"""
        user_id = update.effective_user.id if update.effective_user else None
        
        # Логируем полную информацию об ошибке
        logger.error(f"Ошибка приложения: {type(error).__name__}: {error}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        
        error_tracker.log_error('application_error', user_id, str(error))
        
        # Отправляем пользователю понятное сообщение
        try:
            if update.callback_query:
                await update.callback_query.answer("❌ Произошла ошибка")
                await update.callback_query.edit_message_text(
                    "🔧 **Техническая ошибка**\n\n"
                    "Что-то пошло не так. Мы уже работаем над исправлением.\n\n"
                    "Попробуйте:\n"
                    "• Перезапустить бота командой /start\n"
                    "• Очистить данные командой /clear\n"
                    "• Обратиться в поддержку /support",
                    parse_mode=ParseMode.MARKDOWN,
                    reply_markup=get_main_menu_keyboard()
                )
            else:
                await update.effective_chat.send_message(
                    "🔧 **Техническая ошибка**\n\n"
                    "Что-то пошло не так. Мы уже работаем над исправлением.\n\n"
                    "Попробуйте:\n"
                    "• Перезапустить бота командой /start\n"
                    "• Очистить данные командой /clear\n"
                    "• Обратиться в поддержку /support",
                    parse_mode=ParseMode.MARKDOWN,
                    reply_markup=get_main_menu_keyboard()
                )
        except Exception as send_error:
            logger.error(f"Не удалось отправить сообщение об ошибке: {send_error}")


def handle_errors(func):
    """Декоратор для обработки ошибок в функциях"""
    @wraps(func)
    async def wrapper(*args, **kwargs):
        try:
            return await func(*args, **kwargs)
        except TelegramError as e:
            # Находим update в аргументах
            update = None
            context = None
            
            for arg in args:
                if isinstance(arg, Update):
                    update = arg
                    break
            
            # Ищем context в args или kwargs
            if len(args) > 1:
                context = args[1] if hasattr(args[1], 'bot') else None
            if not context:
                context = kwargs.get('context')
            
            if update and context:
                await BotErrorHandler.handle_telegram_error(update, context, e)
            else:
                logger.error(f"Telegram ошибка без контекста: {e}")
            
        except Exception as e:
            # Находим update в аргументах
            update = None
            context = None
            
            for arg in args:
                if isinstance(arg, Update):
                    update = arg
                    break
            
            # Ищем context в args или kwargs
            if len(args) > 1:
                context = args[1] if hasattr(args[1], 'bot') else None
            if not context:
                context = kwargs.get('context')
            
            if update and context:
                await BotErrorHandler.handle_application_error(update, context, e)
            else:
                logger.error(f"Ошибка приложения без контекста: {e}")
                logger.error(f"Traceback: {traceback.format_exc()}")
    
    return wrapper


def safe_telegram_call(retries: int = 3, delay: float = 1.0):
    """Декоратор для безопасных вызовов Telegram API с повторами"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            last_error = None
            
            for attempt in range(retries):
                try:
                    return await func(*args, **kwargs)
                    
                except RetryAfter as e:
                    wait_time = e.retry_after + 0.1
                    logger.warning(f"Rate limit hit, waiting {wait_time}s (attempt {attempt + 1}/{retries})")
                    await asyncio.sleep(wait_time)
                    last_error = e
                    
                except NetworkError as e:
                    if attempt < retries - 1:
                        wait_time = delay * (2 ** attempt)
                        logger.warning(f"Network error, retrying in {wait_time}s (attempt {attempt + 1}/{retries})")
                        await asyncio.sleep(wait_time)
                        last_error = e
                    else:
                        raise e
                        
                except BadRequest as e:
                    # BadRequest обычно не стоит повторять
                    raise e
                    
                except Exception as e:
                    if attempt < retries - 1:
                        wait_time = delay * (2 ** attempt)
                        logger.warning(f"Error {type(e).__name__}, retrying in {wait_time}s (attempt {attempt + 1}/{retries})")
                        await asyncio.sleep(wait_time)
                        last_error = e
                    else:
                        raise e
            
            # Если все попытки исчерпаны
            if last_error:
                raise last_error
                
        return wrapper
    return decorator


async def global_error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Глобальный обработчик ошибок для приложения"""
    logger.error("Exception while handling an update:", exc_info=context.error)
    
    # Получаем информацию об обновлении
    update_str = update.to_dict() if hasattr(update, 'to_dict') else str(update)
    logger.error(f"Update: {update_str}")
    
    # Если это Update объект, обрабатываем соответственно
    if isinstance(update, Update):
        if isinstance(context.error, TelegramError):
            await BotErrorHandler.handle_telegram_error(update, context, context.error)
        else:
            await BotErrorHandler.handle_application_error(update, context, context.error)


class PerformanceMonitor:
    """Мониторинг производительности"""
    
    def __init__(self):
        self.function_times = {}
        self.slow_functions = []
        self.max_slow_functions = 50
    
    def log_execution_time(self, function_name: str, execution_time: float):
        """Логирование времени выполнения функции"""
        if function_name not in self.function_times:
            self.function_times[function_name] = []
        
        self.function_times[function_name].append(execution_time)
        
        # Предупреждение о медленных функциях
        if execution_time > 2.0:  # Больше 2 секунд
            slow_entry = {
                'function': function_name,
                'time': execution_time,
                'timestamp': datetime.now().isoformat()
            }
            
            self.slow_functions.append(slow_entry)
            if len(self.slow_functions) > self.max_slow_functions:
                self.slow_functions.pop(0)
            
            logger.warning(f"Медленная функция {function_name}: {execution_time:.2f}с")
    
    def get_stats(self) -> Dict[str, Any]:
        """Получить статистику производительности"""
        stats = {}
        
        for func_name, times in self.function_times.items():
            if times:
                stats[func_name] = {
                    'calls': len(times),
                    'avg_time': sum(times) / len(times),
                    'max_time': max(times),
                    'min_time': min(times)
                }
        
        return {
            'function_stats': stats,
            'slow_functions': self.slow_functions[-10:],  # Последние 10
            'total_functions_monitored': len(self.function_times)
        }


# Глобальный монитор производительности
performance_monitor = PerformanceMonitor()


def monitor_performance(func):
    """Декоратор для мониторинга производительности"""
    @wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = asyncio.get_event_loop().time()
        
        try:
            result = await func(*args, **kwargs)
            return result
        finally:
            end_time = asyncio.get_event_loop().time()
            execution_time = end_time - start_time
            performance_monitor.log_execution_time(func.__name__, execution_time)
    
    return wrapper