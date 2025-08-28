#!/usr/bin/env python3
"""
Тест оптимизированного JobSearch Bot
"""
import asyncio
import sys
import time
from pathlib import Path

# Добавляем текущую директорию в path
sys.path.insert(0, str(Path(__file__).parent))

from user_state_manager import user_state_manager, UserAction
from error_handler import error_tracker, performance_monitor
from recommendation_engine import recommendation_engine
from performance_optimizer import performance_optimizer
from keyboards import KeyboardFactory


def test_user_state_manager():
    """Тест менеджера состояний пользователей"""
    print("🧪 Тестирование UserStateManager...")
    
    user_id = 12345
    
    # Тест базовых операций
    user_state_manager.update_state(user_id, UserAction.WAITING_KEYWORDS, context_data="test")
    assert user_state_manager.is_waiting_input(user_id)
    
    # Тест получения состояния
    state = user_state_manager.get_state(user_id)
    assert state.action == UserAction.WAITING_KEYWORDS
    
    # Тест очистки
    user_state_manager.clear_state(user_id)
    new_state = user_state_manager.get_state(user_id)
    assert new_state.action == UserAction.IDLE
    
    print("✅ UserStateManager работает корректно")


def test_error_handler():
    """Тест обработчика ошибок"""
    print("🧪 Тестирование ErrorHandler...")
    
    # Тест записи ошибки
    error_tracker.log_error("test_error", user_id=12345, details="Test error details")
    
    # Тест получения статистики
    stats = error_tracker.get_stats()
    assert stats['total_errors'] > 0
    assert 'test_error' in stats['error_types']
    
    print("✅ ErrorHandler работает корректно")


def test_recommendation_engine():
    """Тест движка рекомендаций"""
    print("🧪 Тестирование RecommendationEngine...")
    
    user_id = 12345
    job_data = {
        'id': 'test_job_1',
        'title': 'Python Developer',
        'company': 'Tech Corp',
        'location': 'Москва',
        'description': 'Python Django разработчик'
    }
    
    # Тест лайка
    success = recommendation_engine.like_job(user_id, 'test_job_1', job_data)
    assert success
    
    # Тест получения инсайтов
    insights = recommendation_engine.get_user_insights(user_id)
    assert 'interaction_count' in insights
    
    # Тест дизлайка
    success = recommendation_engine.dislike_job(user_id, 'test_job_2', {
        'id': 'test_job_2',
        'title': 'Java Developer',
        'company': 'Old Corp'
    })
    assert success
    
    print("✅ RecommendationEngine работает корректно")


def test_performance_optimizer():
    """Тест оптимизатора производительности"""
    print("🧪 Тестирование PerformanceOptimizer...")
    
    # Тест метрик
    metrics = performance_optimizer.get_system_metrics()
    assert hasattr(metrics, 'cpu_percent')
    assert hasattr(metrics, 'memory_mb')
    
    # Тест отчета
    report = performance_optimizer.get_performance_report()
    assert 'system_metrics' in report
    assert 'performance_metrics' in report
    
    print("✅ PerformanceOptimizer работает корректно")


def test_keyboards():
    """Тест клавиатур"""
    print("🧪 Тестирование Keyboards...")
    
    # Тест основных клавиатур
    main_kb = KeyboardFactory.get_main_menu_keyboard()
    assert main_kb is not None
    
    search_kb = KeyboardFactory.get_search_filters_keyboard()
    assert search_kb is not None
    
    salary_kb = KeyboardFactory.get_salary_keyboard()
    assert salary_kb is not None
    
    # Тест специальных клавиатур
    job_kb = KeyboardFactory.get_job_actions_keyboard("test_job_1")
    assert job_kb is not None
    
    pagination_kb = KeyboardFactory.get_pagination_keyboard(0, 5, 50)
    assert pagination_kb is not None
    
    print("✅ Keyboards работают корректно")


async def test_async_components():
    """Тест асинхронных компонентов"""
    print("🧪 Тестирование асинхронных компонентов...")
    
    # Тест асинхронного выполнения
    async def dummy_task():
        await asyncio.sleep(0.1)
        return "success"
    
    # Тест оптимизированного выполнения
    result = await performance_optimizer.execute_with_optimization(
        dummy_task(), 
        "test_task"
    )
    assert result == "success"
    
    # Тест в отдельном потоке
    def blocking_task():
        time.sleep(0.1)
        return "blocking_success"
    
    result = await performance_optimizer.run_in_thread(blocking_task)
    assert result == "blocking_success"
    
    print("✅ Асинхронные компоненты работают корректно")


def test_integration():
    """Интеграционный тест"""
    print("🧪 Интеграционное тестирование...")
    
    user_id = 12345
    
    # Симулируем пользовательский поток
    # 1. Пользователь начинает поиск
    user_state_manager.update_state(user_id, UserAction.BROWSING_JOBS)
    
    # 2. Просматривает вакансию
    job_data = {
        'id': 'integration_job',
        'title': 'Senior Python Developer',
        'company': 'Great Company',
        'location': 'Санкт-Петербург',
        'salary': '150000',
        'description': 'Senior Python Django developer position'
    }
    
    recommendation_engine.view_job(user_id, 'integration_job', job_data)
    
    # 3. Лайкает вакансию
    recommendation_engine.like_job(user_id, 'integration_job', job_data)
    
    # 4. Получаем рекомендации
    jobs = [job_data]  # В реальности здесь был бы список вакансий
    recommendations = recommendation_engine.get_job_recommendations(user_id, jobs)
    
    # 5. Проверяем инсайты
    insights = recommendation_engine.get_user_insights(user_id)
    assert insights['interaction_count'] > 0
    
    print("✅ Интеграционный тест пройден")


def print_statistics():
    """Вывод статистики после тестов"""
    print("\n📊 Статистика после тестирования:")
    
    # Статистика ошибок
    error_stats = error_tracker.get_stats()
    print(f"❌ Ошибок зафиксировано: {error_stats['total_errors']}")
    
    # Статистика производительности
    perf_stats = performance_monitor.get_stats()
    print(f"⚡ Функций отслеживается: {perf_stats['total_functions_monitored']}")
    
    # Статистика состояний пользователей
    state_stats = user_state_manager.get_system_stats()
    print(f"👥 Пользователей в системе: {state_stats['total_users']}")
    print(f"💾 Использование памяти: {state_stats['memory_usage_mb']:.2f} МБ")
    
    # Статистика рекомендаций
    rec_stats = recommendation_engine.get_statistics()
    print(f"🎯 Взаимодействий: {rec_stats['total_interactions']}")
    print(f"🎯 Пользователей с предпочтениями: {rec_stats['total_users']}")
    
    # Системные метрики
    system_metrics = performance_optimizer.get_system_metrics()
    print(f"🖥️ CPU: {system_metrics.cpu_percent:.1f}%")
    print(f"🖥️ RAM: {system_metrics.memory_mb:.1f} МБ")
    print(f"🖥️ Потоки: {system_metrics.active_threads}")


async def main():
    """Главная функция тестирования"""
    print("🚀 Запуск тестирования оптимизированного JobSearch Bot\n")
    
    try:
        # Синхронные тесты
        test_user_state_manager()
        test_error_handler()
        test_recommendation_engine()
        test_performance_optimizer()
        test_keyboards()
        
        # Асинхронные тесты
        await test_async_components()
        
        # Интеграционный тест
        test_integration()
        
        print("\n🎉 Все тесты пройдены успешно!")
        
    except Exception as e:
        print(f"\n💥 Ошибка в тестах: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        print_statistics()
    
    return True


if __name__ == "__main__":
    print("=" * 60)
    print("🤖 ТЕСТИРОВАНИЕ OPTIMIZED JOBSEARCH BOT v2.0")
    print("=" * 60)
    
    # Запускаем тесты
    success = asyncio.run(main())
    
    if success:
        print("\n✅ Все компоненты работают корректно!")
        print("🚀 Бот готов к запуску!")
        sys.exit(0)
    else:
        print("\n❌ Обнаружены проблемы в компонентах")
        sys.exit(1)