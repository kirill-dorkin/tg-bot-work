"""
Оптимизированный Telegram бот для поиска вакансий
Модульная архитектура с разделением обязанностей
"""
import asyncio
import logging
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters

from config import TELEGRAM_TOKEN
from handlers.command_handlers import CommandHandlers
from handlers.message_handlers import MessageHandlers
from handlers.callback_handlers import CallbackHandlers
from error_handler import global_error_handler

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Глобальное состояние пользователей
user_states = {}


class JobSearchBot:
    """Основной класс Telegram бота с оптимизированной архитектурой"""
    
    def __init__(self):
        """Инициализация бота и обработчиков"""
        self.application = Application.builder().token(TELEGRAM_TOKEN).build()
        
        # Инициализируем обработчики с общим состоянием
        self.command_handlers = CommandHandlers(user_states)
        self.message_handlers = MessageHandlers(user_states)
        self.callback_handlers = CallbackHandlers(user_states)
        
        self.setup_handlers()
        
        logger.info("JobSearchBot инициализирован с модульной архитектурой")

    def setup_handlers(self):
        """Настройка обработчиков команд и сообщений"""
        # Команды - делегируем обработчикам команд
        self.application.add_handler(CommandHandler("start", self.command_handlers.start_command))
        self.application.add_handler(CommandHandler("help", self.command_handlers.help_command))
        self.application.add_handler(CommandHandler("search", self.command_handlers.search_command))
        self.application.add_handler(CommandHandler("profile", self.command_handlers.profile_command))
        self.application.add_handler(CommandHandler("favorites", self.command_handlers.favorites_command))
        self.application.add_handler(CommandHandler("history", self.command_handlers.history_command))
        self.application.add_handler(CommandHandler("stats", self.command_handlers.stats_command))
        self.application.add_handler(CommandHandler("clear", self.command_handlers.clear_command))
        self.application.add_handler(CommandHandler("support", self.command_handlers.support_command))

        # Обработка текстовых сообщений - делегируем обработчику сообщений
        self.application.add_handler(MessageHandler(
            filters.TEXT & ~filters.COMMAND, 
            self.message_handlers.handle_text_message
        ))

        # Обработка callback-запросов - делегируем callback обработчику
        self.application.add_handler(CallbackQueryHandler(self.handle_callback))
        
        # Добавляем глобальный обработчик ошибок
        self.application.add_error_handler(global_error_handler)

    async def handle_callback(self, update, context):
        """Центральный обработчик callback запросов"""
        query = update.callback_query
        data = query.data
        
        try:
            await query.answer()
            
            # Маршрутизация callback'ов по категориям
            if data in ['search_jobs', 'profile_settings', 'favorites', 'history', 'help', 'main_menu']:
                await self.callback_handlers.handle_main_callback(update, context, data)
            
            elif data.startswith(('salary_', 'employment_', 'experience_', 'remote_', 'start_search', 'reset_filters', 'back_to_filters')):
                await self.callback_handlers.handle_search_callback(update, context, data)
            
            elif data.startswith('salary_'):
                await self.callback_handlers.handle_salary_callback(update, context, data)
            
            elif data.startswith('employment_'):
                await self.callback_handlers.handle_employment_callback(update, context, data)
            
            elif data.startswith('experience_'):
                await self.callback_handlers.handle_experience_callback(update, context, data)
            
            elif data.startswith('remote_'):
                await self.callback_handlers.handle_remote_callback(update, context, data)
            
            elif data.startswith(('setting_', 'back_to_profile', 'clear_data', 'confirm_clear_data')):
                await self.callback_handlers.handle_profile_callback(update, context, data)
            
            elif data.startswith('help_'):
                await self.callback_handlers.handle_help_callback(update, context, data)
            
            elif data.startswith(('favorite_', 'like_', 'dislike_', 'page_')):
                await self.callback_handlers.handle_job_callback(update, context, data)
            
            else:
                logger.warning(f"Неизвестный callback: {data}")
                await query.answer("❌ Неизвестная команда")
                
        except Exception as e:
            logger.error(f"Ошибка в handle_callback: {e}")
            await query.answer("❌ Произошла ошибка")
    
    def run(self):
        logger.info("🚀 Запускаем JobSearch Bot...")
        logger.info("📊 Модульная архитектура активна")
        logger.info("🔧 Все обработчики готовы")
        
        try:
            self.application.run_polling(
                drop_pending_updates=True,
                allowed_updates=['message', 'callback_query']
            )
        except Exception as e:
            logger.error(f"Ошибка запуска бота: {e}")
            raise

if __name__ == '__main__':
    bot = JobSearchBot()
    bot.run()
