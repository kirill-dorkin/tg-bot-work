#!/usr/bin/env python3
"""
Запуск JobSearch Bot
"""

import sys
import os
import argparse
from loguru import logger

# Добавляем текущую директорию в путь
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bot import JobSearchBot


def setup_logging(log_level: str = "INFO"):
    """Настройка логирования"""
    # Убираем стандартный обработчик
    logger.remove()
    
    # Добавляем обработчик для консоли
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=log_level,
        colorize=True
    )
    
    # Добавляем обработчик для файла
    logger.add(
        "logs/bot.log",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level=log_level,
        rotation="1 day",
        retention="7 days",
        compression="zip"
    )


def main():
    """Главная функция"""
    parser = argparse.ArgumentParser(description="JobSearch Bot - Telegram бот для поиска вакансий")
    parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        default="INFO",
        help="Уровень логирования (по умолчанию: INFO)"
    )
    parser.add_argument(
        "--config",
        help="Путь к файлу конфигурации"
    )
    
    args = parser.parse_args()
    
    # Создаем директорию для логов
    os.makedirs("logs", exist_ok=True)
    
    # Настраиваем логирование
    setup_logging(args.log_level)
    
    logger.info("Запуск JobSearch Bot...")
    logger.info(f"Уровень логирования: {args.log_level}")
    
    try:
        # Создаем и запускаем бота
        bot = JobSearchBot()
        bot.run()
    except KeyboardInterrupt:
        logger.info("Бот остановлен пользователем")
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main() 