"""
Модуль для оптимизации производительности бота
"""
import asyncio
import time
import gc
import psutil
import logging
from typing import Dict, Any, Optional, List
from functools import wraps
from dataclasses import dataclass
from concurrent.futures import ThreadPoolExecutor
import threading

logger = logging.getLogger(__name__)


@dataclass
class PerformanceMetrics:
    """Метрики производительности"""
    cpu_percent: float
    memory_mb: float
    active_threads: int
    pending_tasks: int
    response_time_avg: float
    requests_per_minute: int
    error_rate: float


class AsyncTaskManager:
    """Менеджер асинхронных задач"""
    
    def __init__(self, max_concurrent_tasks: int = 50):
        self.max_concurrent_tasks = max_concurrent_tasks
        self.semaphore = asyncio.Semaphore(max_concurrent_tasks)
        self.active_tasks = set()
        self.completed_tasks = 0
        self.failed_tasks = 0
        
    async def execute_task(self, coro, task_name: str = "unknown"):
        """Выполнить задачу с контролем параллелизма"""
        async with self.semaphore:
            task = asyncio.create_task(coro, name=task_name)
            self.active_tasks.add(task)
            
            try:
                result = await task
                self.completed_tasks += 1
                return result
            except Exception as e:
                self.failed_tasks += 1
                logger.error(f"Ошибка в задаче {task_name}: {e}")
                raise
            finally:
                self.active_tasks.discard(task)
    
    def get_stats(self) -> Dict[str, Any]:
        """Получить статистику задач"""
        return {
            'active_tasks': len(self.active_tasks),
            'completed_tasks': self.completed_tasks,
            'failed_tasks': self.failed_tasks,
            'max_concurrent': self.max_concurrent_tasks,
            'success_rate': self.completed_tasks / (self.completed_tasks + self.failed_tasks) if (self.completed_tasks + self.failed_tasks) > 0 else 0
        }


class ResponseTimeTracker:
    """Отслеживание времени ответа"""
    
    def __init__(self, window_size: int = 100):
        self.window_size = window_size
        self.response_times = []
        self.requests_count = 0
        self.start_time = time.time()
        
    def record_response_time(self, response_time: float):
        """Записать время ответа"""
        self.response_times.append(response_time)
        self.requests_count += 1
        
        # Ограничиваем размер окна
        if len(self.response_times) > self.window_size:
            self.response_times.pop(0)
    
    def get_average_response_time(self) -> float:
        """Получить среднее время ответа"""
        return sum(self.response_times) / len(self.response_times) if self.response_times else 0.0
    
    def get_requests_per_minute(self) -> float:
        """Получить количество запросов в минуту"""
        elapsed = time.time() - self.start_time
        return (self.requests_count / elapsed) * 60 if elapsed > 0 else 0.0


class MemoryManager:
    """Менеджер памяти"""
    
    def __init__(self):
        self.gc_threshold = 100  # МБ
        self.last_cleanup = time.time()
        self.cleanup_interval = 300  # 5 минут
        
    def check_memory_usage(self) -> float:
        """Проверить использование памяти в МБ"""
        process = psutil.Process()
        return process.memory_info().rss / 1024 / 1024
    
    def force_garbage_collection(self):
        """Принудительная сборка мусора"""
        before = self.check_memory_usage()
        gc.collect()
        after = self.check_memory_usage()
        
        freed = before - after
        if freed > 0:
            logger.info(f"🧹 Освобождено {freed:.2f} МБ памяти")
        
        self.last_cleanup = time.time()
    
    def auto_cleanup(self):
        """Автоматическая очистка памяти"""
        current_time = time.time()
        memory_usage = self.check_memory_usage()
        
        # Очистка по времени или по использованию памяти
        if (current_time - self.last_cleanup > self.cleanup_interval or 
            memory_usage > self.gc_threshold):
            self.force_garbage_collection()


class CacheOptimizer:
    """Оптимизатор кэша"""
    
    def __init__(self):
        self.cache_stats = {
            'hits': 0,
            'misses': 0,
            'evictions': 0
        }
        
    def record_cache_hit(self):
        """Записать попадание в кэш"""
        self.cache_stats['hits'] += 1
    
    def record_cache_miss(self):
        """Записать промах кэша"""
        self.cache_stats['misses'] += 1
    
    def record_cache_eviction(self):
        """Записать вытеснение из кэша"""
        self.cache_stats['evictions'] += 1
    
    def get_hit_rate(self) -> float:
        """Получить коэффициент попаданий"""
        total = self.cache_stats['hits'] + self.cache_stats['misses']
        return self.cache_stats['hits'] / total if total > 0 else 0.0


class PerformanceOptimizer:
    """Основной оптимизатор производительности"""
    
    def __init__(self):
        self.task_manager = AsyncTaskManager()
        self.response_tracker = ResponseTimeTracker()
        self.memory_manager = MemoryManager()
        self.cache_optimizer = CacheOptimizer()
        self.thread_pool = ThreadPoolExecutor(max_workers=4, thread_name_prefix="bot_worker")
        
        # Метрики
        self.error_count = 0
        self.total_requests = 0
        
    def get_system_metrics(self) -> PerformanceMetrics:
        """Получить системные метрики"""
        process = psutil.Process()
        
        return PerformanceMetrics(
            cpu_percent=process.cpu_percent(),
            memory_mb=process.memory_info().rss / 1024 / 1024,
            active_threads=threading.active_count(),
            pending_tasks=len(self.task_manager.active_tasks),
            response_time_avg=self.response_tracker.get_average_response_time(),
            requests_per_minute=int(self.response_tracker.get_requests_per_minute()),
            error_rate=self.error_count / self.total_requests if self.total_requests > 0 else 0.0
        )
    
    async def execute_with_optimization(self, coro, task_name: str = "task"):
        """Выполнить корутину с оптимизацией"""
        start_time = time.time()
        self.total_requests += 1
        
        try:
            # Проверяем память перед выполнением
            self.memory_manager.auto_cleanup()
            
            # Выполняем задачу через менеджер
            result = await self.task_manager.execute_task(coro, task_name)
            
            return result
            
        except Exception as e:
            self.error_count += 1
            logger.error(f"Ошибка при выполнении {task_name}: {e}")
            raise
        finally:
            # Записываем время ответа
            response_time = time.time() - start_time
            self.response_tracker.record_response_time(response_time)
    
    async def run_in_thread(self, func, *args, **kwargs):
        """Выполнить блокирующую функцию в отдельном потоке"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.thread_pool, func, *args, **kwargs)
    
    def get_performance_report(self) -> Dict[str, Any]:
        """Получить отчет о производительности"""
        metrics = self.get_system_metrics()
        task_stats = self.task_manager.get_stats()
        
        return {
            'system_metrics': {
                'cpu_percent': metrics.cpu_percent,
                'memory_mb': metrics.memory_mb,
                'active_threads': metrics.active_threads,
                'pending_tasks': metrics.pending_tasks
            },
            'performance_metrics': {
                'avg_response_time': metrics.response_time_avg,
                'requests_per_minute': metrics.requests_per_minute,
                'error_rate': metrics.error_rate,
                'cache_hit_rate': self.cache_optimizer.get_hit_rate()
            },
            'task_metrics': task_stats,
            'cache_stats': self.cache_optimizer.cache_stats.copy()
        }
    
    def optimize_if_needed(self):
        """Оптимизация при необходимости"""
        metrics = self.get_system_metrics()
        
        # Критические пороги
        if metrics.memory_mb > 500:  # 500 МБ
            logger.warning("⚠️ Высокое использование памяти, запускаем очистку")
            self.memory_manager.force_garbage_collection()
        
        if metrics.cpu_percent > 80:
            logger.warning("⚠️ Высокая загрузка CPU")
            # Можно добавить логику снижения нагрузки
        
        if metrics.error_rate > 0.1:  # 10% ошибок
            logger.warning("⚠️ Высокий уровень ошибок")
        
        if metrics.response_time_avg > 5.0:  # 5 секунд
            logger.warning("⚠️ Медленное время ответа")
    
    async def start_monitoring(self, interval: int = 60):
        """Запустить мониторинг производительности"""
        while True:
            try:
                self.optimize_if_needed()
                
                # Логируем статистику каждые 5 минут
                if int(time.time()) % 300 == 0:
                    report = self.get_performance_report()
                    logger.info(f"📊 Статистика: CPU {report['system_metrics']['cpu_percent']:.1f}%, "
                              f"RAM {report['system_metrics']['memory_mb']:.1f}MB, "
                              f"RPS {report['performance_metrics']['requests_per_minute']}")
                
                await asyncio.sleep(interval)
                
            except Exception as e:
                logger.error(f"Ошибка мониторинга: {e}")
                await asyncio.sleep(interval)
    
    def shutdown(self):
        """Корректное завершение работы"""
        logger.info("🛑 Завершение работы оптимизатора производительности")
        
        # Завершаем пул потоков
        self.thread_pool.shutdown(wait=True)
        
        # Финальная очистка памяти
        self.memory_manager.force_garbage_collection()
        
        # Логируем финальную статистику
        final_report = self.get_performance_report()
        logger.info(f"📊 Финальная статистика: {final_report}")


# Глобальный оптимизатор производительности
performance_optimizer = PerformanceOptimizer()


# Декораторы для оптимизации

def optimize_performance(task_name: str = "unknown"):
    """Декоратор для оптимизации производительности функций"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            return await performance_optimizer.execute_with_optimization(
                func(*args, **kwargs), 
                task_name
            )
        return wrapper
    return decorator


def run_in_thread(func):
    """Декоратор для выполнения блокирующих функций в отдельном потоке"""
    @wraps(func)
    async def wrapper(*args, **kwargs):
        return await performance_optimizer.run_in_thread(func, *args, **kwargs)
    return wrapper


def cache_result(ttl: int = 300):
    """Декоратор для кэширования результатов функций"""
    def decorator(func):
        cache = {}
        
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Создаем ключ кэша
            cache_key = str(args) + str(sorted(kwargs.items()))
            
            # Проверяем кэш
            if cache_key in cache:
                result, timestamp = cache[cache_key]
                if time.time() - timestamp < ttl:
                    performance_optimizer.cache_optimizer.record_cache_hit()
                    return result
                else:
                    # Устаревший результат
                    del cache[cache_key]
                    performance_optimizer.cache_optimizer.record_cache_eviction()
            
            # Промах кэша
            performance_optimizer.cache_optimizer.record_cache_miss()
            
            # Вычисляем результат
            result = await func(*args, **kwargs)
            
            # Сохраняем в кэш
            cache[cache_key] = (result, time.time())
            
            return result
        
        return wrapper
    return decorator


def batch_requests(batch_size: int = 10, timeout: float = 1.0):
    """Декоратор для группировки запросов в батчи"""
    def decorator(func):
        pending_requests = []
        last_batch_time = time.time()
        
        @wraps(func)
        async def wrapper(*args, **kwargs):
            nonlocal last_batch_time
            
            # Добавляем запрос в очередь
            future = asyncio.Future()
            pending_requests.append((future, args, kwargs))
            
            # Проверяем условия для запуска батча
            should_process = (
                len(pending_requests) >= batch_size or 
                time.time() - last_batch_time > timeout
            )
            
            if should_process and pending_requests:
                # Обрабатываем батч
                batch = pending_requests[:batch_size]
                pending_requests[:batch_size] = []
                last_batch_time = time.time()
                
                # Запускаем все запросы в батче параллельно
                tasks = []
                for future, req_args, req_kwargs in batch:
                    task = asyncio.create_task(func(*req_args, **req_kwargs))
                    tasks.append((future, task))
                
                # Ждем результаты и передаем их в futures
                for future, task in tasks:
                    try:
                        result = await task
                        future.set_result(result)
                    except Exception as e:
                        future.set_exception(e)
            
            # Возвращаем результат для текущего запроса
            return await future
        
        return wrapper
    return decorator