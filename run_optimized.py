"""
Главный файл для запуска Telegram бота с улучшенными функциями
"""
import asyncio
import argparse
import sys
import os
import signal
from pathlib import Path
from loguru import logger

from bot import JobSearchBot
from error_handler import error_tracker, performance_monitor
from user_state_manager import user_state_manager
from recommendation_engine import recommendation_engine


def setup_logging(level: str = "INFO", log_to_file: bool = True):
    """Настройка логирования с помощью loguru"""
    logger.remove()  # Удаляем стандартный обработчик
    
    # Добавляем цветной вывод в консоль
    logger.add(
        sys.stderr,
        level=level,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
               "<level>{level: <8}</level> | "
               "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
               "<level>{message}</level>",
        colorize=True
    )
    
    # Добавляем запись в файл (если требуется)
    if log_to_file:
        # Создаем директорию для логов
        logs_dir = Path("logs")
        logs_dir.mkdir(exist_ok=True)
        
        logger.add(
            "logs/bot_{time:YYYY-MM-DD}.log",
            level="DEBUG",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} | {message}",
            rotation="00:00",  # Новый файл каждый день
            retention="30 days",
            compression="zip",
            enqueue=True  # Асинхронная запись
        )
        
        # Отдельный файл для ошибок
        logger.add(
            "logs/errors_{time:YYYY-MM-DD}.log",
            level="ERROR",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} | {message}",
            rotation="00:00",
            retention="60 days",
            compression="zip",
            enqueue=True
        )


def setup_directories():
    """Создание необходимых директорий"""
    directories = ["logs", "data", "cache"]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        logger.debug(f"📁 Директория {directory} готова")


def check_environment():
    """Проверка переменных окружения"""
    required_vars = ["TELEGRAM_TOKEN", "JOOBLE_API_KEY"]
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        logger.error(f"❌ Отсутствуют переменные окружения: {', '.join(missing_vars)}")
        logger.info("💡 Создайте файл .env или установите переменные окружения")
        return False
    
    logger.info("✅ Все переменные окружения настроены")
    return True


def parse_arguments():
    """Парсинг аргументов командной строки"""
    parser = argparse.ArgumentParser(
        description="Telegram Job Search Bot с улучшенными функциями",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:
  python run.py                          # Запуск с настройками по умолчанию
  python run.py --log-level DEBUG        # Подробное логирование
  python run.py --no-file-logging        # Без записи в файлы
  python run.py --stats                  # Показать статистику и выйти
  python run.py --cleanup                # Очистить кэш и выйти
        """
    )
    
    parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="INFO",
        help="Уровень логирования (по умолчанию: INFO)"
    )
    
    parser.add_argument(
        "--no-file-logging",
        action="store_true",
        help="Отключить запись логов в файлы"
    )
    
    parser.add_argument(
        "--stats",
        action="store_true",
        help="Показать статистику и выйти"
    )
    
    parser.add_argument(
        "--cleanup",
        action="store_true",
        help="Очистить кэш и состояния пользователей"
    )
    
    parser.add_argument(
        "--port",
        type=int,
        help="Порт для webhook (если используется)"
    )
    
    return parser.parse_args()


def print_startup_banner():
    """Красивый баннер при запуске"""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                    🤖 JobSearch Bot v2.0                    ║
║                                                              ║
║  🔍 Интеллектуальный поиск вакансий                         ║
║  ❤️ Система лайков и рекомендаций                           ║
║  📊 Персонализированная аналитика                           ║
║  🚀 Модульная архитектура                                   ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def setup_signal_handlers():
    """Настройка обработчиков сигналов"""
    def signal_handler(signum, frame):
        logger.info(f"🛑 Получен сигнал {signum}")
        # Здесь можно добавить логику graceful shutdown
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)


async def show_statistics():
    """Показать статистику системы"""
    logger.info("📊 Сбор статистики...")
    
    # Статистика ошибок
    error_stats = error_tracker.get_stats()
    logger.info(f"❌ Всего ошибок: {error_stats['total_errors']}")
    
    # Статистика производительности
    perf_stats = performance_monitor.get_stats()
    logger.info(f"⚡ Отслеживается функций: {perf_stats['total_functions_monitored']}")
    
    # Статистика состояний пользователей
    state_stats = user_state_manager.get_system_stats()
    logger.info(f"👥 Всего пользователей: {state_stats['total_users']}")
    logger.info(f"👥 Активных пользователей: {state_stats['active_users']}")
    logger.info(f"💾 Использование памяти: {state_stats['memory_usage_mb']:.2f} МБ")
    
    # Статистика рекомендаций
    rec_stats = recommendation_engine.get_statistics()
    logger.info(f"🎯 Всего взаимодействий: {rec_stats['total_interactions']}")
    logger.info(f"🎯 Пользователей с предпочтениями: {rec_stats['total_users']}")


async def cleanup_data():
    """Очистка данных"""
    logger.info("🧹 Очистка данных...")
    
    # Очистка состояний пользователей
    user_state_manager.force_cleanup()
    logger.info("✅ Состояния пользователей очищены")
    
    # Можно добавить очистку других данных
    logger.info("✅ Очистка завершена")


async def main():
    """Главная функция"""
    args = parse_arguments()
    
    print_startup_banner()
    setup_logging(args.log_level, not args.no_file_logging)
    setup_directories()
    setup_signal_handlers()
    
    logger.info("🔧 Инициализация JobSearch Bot v2.0...")
    logger.info(f"📊 Уровень логирования: {args.log_level}")
    
    # Проверяем окружение
    if not check_environment():
        sys.exit(1)
    
    # Обработка специальных команд
    if args.stats:
        await show_statistics()
        return
    
    if args.cleanup:
        await cleanup_data()
        return
    
    # Основной запуск бота
    try:
        logger.info("🚀 Запуск основных компонентов...")
        
        bot = JobSearchBot()
        
        logger.info("✅ Все компоненты готовы")
        logger.info("🤖 JobSearch Bot запущен и готов к работе!")
        
        await bot.run()
        
    except KeyboardInterrupt:
        logger.info("👋 Получен сигнал завершения (Ctrl+C)")
    except Exception as e:
        logger.error(f"💥 Критическая ошибка: {e}")
        logger.exception("Детали ошибки:")
        sys.exit(1)
    finally:
        logger.info("🏁 JobSearch Bot остановлен")
        
        # Показываем финальную статистику
        logger.info("📊 Финальная статистика:")
        await show_statistics()


if __name__ == "__main__":
    # Проверяем версию Python
    if sys.version_info < (3, 8):
        print("❌ Требуется Python 3.8 или выше")
        sys.exit(1)
    
    # Запускаем основную функцию
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 До свидания!")
    except Exception as e:
        print(f"💥 Фатальная ошибка: {e}")
        sys.exit(1)