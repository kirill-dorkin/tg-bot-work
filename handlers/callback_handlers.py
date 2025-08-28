"""
Модуль для обработки callback запросов
"""
import logging
from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes

from config import RESULTS_PER_PAGE
from jooble_api import JoobleAPI
from user_manager import UserManager
from job_formatter import JobFormatter
from user_state_manager import user_state_manager, UserAction
from error_handler import handle_errors, monitor_performance
from keyboards import (
    get_main_menu_keyboard, get_search_filters_keyboard, get_salary_keyboard,
    get_employment_keyboard, get_experience_keyboard, get_remote_keyboard,
    get_job_actions_keyboard, get_profile_settings_keyboard, get_help_keyboard,
    get_back_to_profile_keyboard, get_back_to_filters_keyboard, get_confirm_clear_keyboard,
    KeyboardFactory
)

logger = logging.getLogger(__name__)

# Глобальные объекты
jooble_api = JoobleAPI()
user_manager = UserManager()
job_formatter = JobFormatter()


class CallbackHandlers:
    """Класс для обработки всех callback запросов"""
    
    def __init__(self, user_states):
        self.user_states = user_states
    
    @handle_errors
    @monitor_performance
    async def handle_main_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE, data: str):
        """Обработка основных callback'ов меню"""
        query = update.callback_query
        user_id = update.effective_user.id
        
        if data == 'search_jobs':
            user_state_manager.update_state(user_id, UserAction.IDLE)
            await self.show_search_filters(update, context)
        elif data == 'profile_settings':
            user_state_manager.update_state(user_id, UserAction.IN_SETTINGS)
            await self.show_profile_settings(update, context)
        elif data == 'favorites':
            user_state_manager.update_state(user_id, UserAction.IN_FAVORITES)
            await self.show_favorites(update, context)
        elif data == 'history':
            user_state_manager.update_state(user_id, UserAction.IN_HISTORY)
            await self.show_history(update, context)
        elif data == 'help':
            user_state_manager.update_state(user_id, UserAction.IDLE)
            await self.show_help(update, context)
        elif data == 'main_menu':
            user_state_manager.clear_state(user_id)
            await self.show_main_menu(update, context)
        else:
            await query.answer("❌ Неизвестная команда")
    
    async def handle_search_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE, data: str):
        """Обработка callback'ов поиска"""
        query = update.callback_query
        user_id = update.effective_user.id
        
        try:
            if data == 'salary_filter':
                await query.edit_message_text(
                    "💰 Выберите диапазон зарплаты:",
                    reply_markup=get_salary_keyboard()
                )
            elif data == 'employment_filter':
                await query.edit_message_text(
                    "🏢 Выберите тип занятости:",
                    reply_markup=get_employment_keyboard()
                )
            elif data == 'experience_filter':
                await query.edit_message_text(
                    "📈 Выберите требуемый опыт:",
                    reply_markup=get_experience_keyboard()
                )
            elif data == 'remote_filter':
                await query.edit_message_text(
                    "🏠 Выберите формат работы:",
                    reply_markup=get_remote_keyboard()
                )
            elif data == 'start_search':
                await self.start_search(update, context)
            elif data == 'reset_filters':
                await self.reset_filters(update, context)
            elif data == 'back_to_filters':
                await self.show_search_filters(update, context)
        except Exception as e:
            logger.error(f"Ошибка в handle_search_callback: {e}")
            await query.answer("❌ Произошла ошибка")
    
    async def handle_salary_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE, data: str):
        """Обработка callback'ов зарплаты"""
        query = update.callback_query
        user_id = update.effective_user.id
        
        try:
            salary_map = {
                'salary_30_50': {'min_salary': 30000, 'max_salary': 50000},
                'salary_50_80': {'min_salary': 50000, 'max_salary': 80000},
                'salary_80_120': {'min_salary': 80000, 'max_salary': 120000},
                'salary_120_plus': {'min_salary': 120000, 'max_salary': None},
                'salary_custom': None
            }
            
            if data in salary_map and data != 'salary_custom':
                salary_data = salary_map[data]
                user_manager.update_user_profile(user_id, **salary_data)
                await query.answer("💰 Зарплата установлена")
                await self.show_search_filters(update, context)
            elif data == 'salary_custom':
                self.user_states[user_id] = {'action': 'waiting_salary'}
                await query.edit_message_text(
                    "💵 Введите желаемую зарплату в формате:\n\n"
                    "• Только минимальную: от 50000\n"
                    "• Только максимальную: до 100000\n"
                    "• Диапазон: 50000-100000",
                    reply_markup=get_back_to_filters_keyboard()
                )
        except Exception as e:
            logger.error(f"Ошибка в handle_salary_callback: {e}")
            await query.answer("❌ Произошла ошибка")
    
    async def handle_employment_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE, data: str):
        """Обработка callback'ов типа занятости"""
        query = update.callback_query
        user_id = update.effective_user.id
        
        try:
            employment_map = {
                'employment_full': 'full',
                'employment_part': 'part',
                'employment_contract': 'contract',
                'employment_intern': 'intern'
            }
            
            if data in employment_map:
                employment = employment_map[data]
                user_manager.update_user_profile(user_id, employment=employment)
                await query.answer(f"🏢 Тип занятости установлен: {employment}")
                await self.show_search_filters(update, context)
        except Exception as e:
            logger.error(f"Ошибка в handle_employment_callback: {e}")
            await query.answer("❌ Произошла ошибка")
    
    async def handle_experience_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE, data: str):
        """Обработка callback'ов опыта работы"""
        query = update.callback_query
        user_id = update.effective_user.id
        
        try:
            experience_map = {
                'experience_entry': 'entry',
                'experience_junior': 'junior',
                'experience_middle': 'middle',
                'experience_senior': 'senior'
            }
            
            if data in experience_map:
                experience = experience_map[data]
                user_manager.update_user_profile(user_id, experience=experience)
                await query.answer(f"📈 Опыт работы установлен: {experience}")
                await self.show_search_filters(update, context)
        except Exception as e:
            logger.error(f"Ошибка в handle_experience_callback: {e}")
            await query.answer("❌ Произошла ошибка")
    
    async def handle_remote_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE, data: str):
        """Обработка callback'ов удаленной работы"""
        query = update.callback_query
        user_id = update.effective_user.id
        
        try:
            remote_map = {
                'remote_only': True,
                'remote_office': False,
                'remote_hybrid': 'hybrid',
                'remote_any': None
            }
            
            if data in remote_map:
                remote = remote_map[data]
                user_manager.update_user_profile(user_id, remote=remote)
                await query.answer("🏠 Формат работы установлен")
                await self.show_search_filters(update, context)
        except Exception as e:
            logger.error(f"Ошибка в handle_remote_callback: {e}")
            await query.answer("❌ Произошла ошибка")
    
    async def handle_profile_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE, data: str):
        """Обработка callback'ов профиля"""
        query = update.callback_query
        user_id = update.effective_user.id
        
        try:
            if data == 'setting_keywords':
                self.user_states[user_id] = {'action': 'waiting_keywords'}
                await query.edit_message_text(
                    "🔑 Введите ключевые слова для поиска вакансий:\n\n"
                    "Например: Python разработчик, Data Scientist, Frontend",
                    reply_markup=get_back_to_profile_keyboard()
                )
            elif data == 'setting_location':
                self.user_states[user_id] = {'action': 'waiting_location'}
                await query.edit_message_text(
                    "📍 Введите город или регион для поиска:\n\n"
                    "Например: Москва, Санкт-Петербург, Новосибирск",
                    reply_markup=get_back_to_profile_keyboard()
                )
            elif data == 'setting_salary':
                self.user_states[user_id] = {'action': 'waiting_salary'}
                await query.edit_message_text(
                    "💵 Введите желаемую зарплату в формате:\n\n"
                    "• Только минимальную: от 50000\n"
                    "• Только максимальную: до 100000\n"
                    "• Диапазон: 50000-100000",
                    reply_markup=get_back_to_profile_keyboard()
                )
            elif data == 'setting_employment':
                await query.edit_message_text(
                    "🏢 Выберите тип занятости:",
                    reply_markup=get_employment_keyboard()
                )
            elif data == 'setting_experience':
                await query.edit_message_text(
                    "📈 Выберите требуемый опыт:",
                    reply_markup=get_experience_keyboard()
                )
            elif data == 'setting_remote':
                await query.edit_message_text(
                    "🏠 Выберите формат работы:",
                    reply_markup=get_remote_keyboard()
                )
            elif data == 'setting_notifications':
                profile = user_manager.get_user_profile(user_id)
                new_status = not profile.get('notifications', True)
                user_manager.update_user_profile(user_id, notifications=new_status)
                status_text = "включены" if new_status else "отключены"
                await query.answer(f"Уведомления {status_text}")
                await self.show_profile_settings(update, context)
            elif data == 'back_to_profile':
                await self.show_profile_settings(update, context)
            elif data == 'clear_data':
                await self.show_confirm_clear(update, context)
            elif data == 'confirm_clear_data':
                await self.clear_user_data(update, context)
        except Exception as e:
            logger.error(f"Ошибка в handle_profile_callback: {e}")
            await query.answer("❌ Произошла ошибка")
    
    async def handle_help_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE, data: str):
        """Обработка callback'ов помощи"""
        query = update.callback_query
        
        try:
            help_texts = {
                'help_usage': """
📖 **Как пользоваться ботом**

1️⃣ **Настройка профиля:**
   • Укажите ключевые слова (ваша специализация)
   • Выберите предпочитаемую локацию
   • Установите желаемую зарплату
   • Выберите тип занятости и опыт

2️⃣ **Поиск вакансий:**
   • Нажмите "🔍 Поиск вакансий"
   • Настройте фильтры
   • Нажмите "🔍 Начать поиск"

3️⃣ **Работа с результатами:**
   • Просматривайте вакансии
   • Добавляйте понравившиеся в избранное
   • Используйте пагинацию для навигации
                """,
                'help_filters': """
🔍 **Фильтры поиска**

💰 **Зарплата:**
   • 30,000 - 50,000 ₽ (начальный уровень)
   • 50,000 - 80,000 ₽ (средний уровень)
   • 80,000 - 120,000 ₽ (высокий уровень)
   • 120,000+ ₽ (топ-уровень)

🏢 **Тип занятости:**
   • Полная занятость (40 часов в неделю)
   • Частичная занятость (20-30 часов)
   • Контракт (временная работа)
   • Стажировка (для студентов)

📈 **Опыт работы:**
   • Без опыта (entry level)
   • Junior (1-2 года)
   • Middle (3-5 лет)
   • Senior (5+ лет)

🏠 **Формат работы:**
   • Только удаленно
   • Только в офисе
   • Гибрид (удаленно + офис)
   • Не важно
                """,
                'help_tips': """
💡 **Советы по поиску**

🔑 **Ключевые слова:**
   • Используйте конкретные технологии: "Python Django", "React Native"
   • Добавляйте синонимы: "разработчик" + "developer"
   • Указывайте уровень: "senior", "lead", "architect"

📍 **Локация:**
   • Указывайте город и регион: "Москва", "СПб"
   • Используйте общие названия: "Удаленно", "Москва/СПб"

💰 **Зарплата:**
   • Устанавливайте реалистичный диапазон
   • Учитывайте опыт и технологии
   • Изучите рынок в вашем регионе

⏰ **Время поиска:**
   • Лучшее время: понедельник-четверг
   • Активность: 9:00-18:00 по МСК
   • Обновляйте поиск каждые 2-3 дня
                """,
                'help_support': """
📞 **Поддержка и помощь**

🆘 **Проблемы с ботом:**
   • Перезапустите бота командой /start
   • Очистите данные командой /clear
   • Проверьте интернет-соединение

🔧 **Технические вопросы:**
   • Проверьте настройки профиля
   • Убедитесь в корректности ключевых слов
   • Проверьте доступность API

📧 **Связь с разработчиками:**
   • Создайте issue в репозитории
   • Опишите проблему подробно
   • Приложите скриншоты ошибок

💬 **Сообщество:**
   • Присоединяйтесь к группе поддержки
   • Делитесь опытом с другими
   • Предлагайте улучшения
                """
            }
            
            if data in help_texts:
                await query.edit_message_text(
                    help_texts[data],
                    parse_mode=ParseMode.MARKDOWN,
                    reply_markup=get_help_keyboard()
                )
        except Exception as e:
            logger.error(f"Ошибка в handle_help_callback: {e}")
            await query.answer("❌ Произошла ошибка")
    
    async def handle_job_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE, data: str):
        """Обработка callback'ов с вакансиями"""
        query = update.callback_query
        user_id = update.effective_user.id
        
        try:
            if data.startswith('favorite_'):
                job_id = data.split('_')[1]
                # Получаем данные о вакансии из контекста или кэша
                job_data = context.user_data.get('current_job', {
                    'id': job_id,
                    'title': 'Вакансия',
                    'company': 'Компания',
                    'location': 'Локация'
                })
                
                success = user_manager.add_to_favorites(user_id, job_id, job_data)
                
                if success:
                    await query.answer("✅ Вакансия добавлена в избранное ❤️")
                else:
                    await query.answer("❌ Ошибка добавления в избранное")
            
            elif data.startswith('like_'):
                job_id = data.split('_')[1]
                # Реализация лайка
                await query.answer("👍 Лайк!")
                # Здесь можно добавить логику сохранения лайка
            
            elif data.startswith('dislike_'):
                job_id = data.split('_')[1]
                # Реализация дизлайка
                await query.answer("👎 Дизлайк")
                # Здесь можно добавить логику сохранения дизлайка
            
            elif data.startswith('page_'):
                page = int(data.split('_')[1])
                # Реализация пагинации
                await self.show_search_results_page(update, context, page)
                
        except Exception as e:
            logger.error(f"Ошибка в handle_job_callback: {e}")
            await query.answer("❌ Произошла ошибка")
    
    # Вспомогательные методы для отображения интерфейса
    async def show_main_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать главное меню"""
        query = update.callback_query
        user = update.effective_user
        
        text = f"""
🏠 **Главное меню**

Привет, {user.first_name}! Что будем делать?

🔍 Поиск вакансий
👤 Настройки профиля  
❤️ Избранные вакансии
📊 История поиска
❓ Помощь
        """
        
        if query:
            await query.edit_message_text(
                text,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=get_main_menu_keyboard()
            )
        else:
            await update.message.reply_text(
                text,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=get_main_menu_keyboard()
            )
    
    async def show_search_filters(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать фильтры поиска"""
        query = update.callback_query
        user_id = update.effective_user.id
        
        profile = user_manager.get_user_profile(user_id)
        filters_text = job_formatter.format_filters_summary(profile)
        
        text = f"""
🔍 **Настройка поиска вакансий**

{filters_text}

Настройте фильтры и начните поиск:
        """
        
        await query.edit_message_text(
            text,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=get_search_filters_keyboard()
        )
    
    async def show_profile_settings(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать настройки профиля"""
        query = update.callback_query
        user_id = update.effective_user.id
        
        profile = user_manager.get_user_profile(user_id)
        
        text = f"""
👤 **Настройки профиля**

🔑 **Ключевые слова:** {profile.get('keywords', 'Не указаны')}
📍 **Локация:** {profile.get('location', 'Не указана')}
💰 **Зарплата:** {profile.get('min_salary', 'Не указана')} - {profile.get('max_salary', 'Не указана')}
🏢 **Тип занятости:** {profile.get('employment', 'Не указан')}
📈 **Опыт:** {profile.get('experience', 'Не указан')}
🏠 **Удаленка:** {profile.get('remote', 'Не указано')}
🔔 **Уведомления:** {'Включены' if profile.get('notifications', True) else 'Отключены'}
        """
        
        await query.edit_message_text(
            text,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=get_profile_settings_keyboard()
        )
    
    async def show_help(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать помощь"""
        query = update.callback_query
        
        text = """
❓ **Помощь**

Выберите раздел:
        """
        
        await query.edit_message_text(
            text,
            reply_markup=get_help_keyboard()
        )
    
    async def show_confirm_clear(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать подтверждение очистки данных"""
        query = update.callback_query
        
        text = """
⚠️ **Подтверждение**

Вы уверены, что хотите очистить все данные профиля?

Это действие нельзя отменить.
        """
        
        await query.edit_message_text(
            text,
            reply_markup=get_confirm_clear_keyboard()
        )
    
    async def clear_user_data(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Очистить данные пользователя"""
        query = update.callback_query
        user_id = update.effective_user.id
        
        try:
            user_manager.clear_user_data(user_id)
            await query.edit_message_text(
                "✅ Данные профиля очищены",
                reply_markup=get_main_menu_keyboard()
            )
        except Exception as e:
            logger.error(f"Ошибка очистки данных: {e}")
            await query.answer("❌ Ошибка очистки данных")
    
    async def start_search(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Начать поиск вакансий"""
        query = update.callback_query
        user_id = update.effective_user.id
        
        try:
            profile = user_manager.get_user_profile(user_id)
            
            if not profile.get('keywords'):
                await query.answer("❌ Укажите ключевые слова в профиле")
                return
            
            await query.answer("🔍 Начинаю поиск...")
            
            # Поиск вакансий
            search_params = {
                'keywords': profile.get('keywords', ''),
                'location': profile.get('location', ''),
                'min_salary': profile.get('min_salary'),
                'max_salary': profile.get('max_salary'),
                'employment': profile.get('employment'),
                'experience': profile.get('experience'),
                'remote': profile.get('remote')
            }
            
            jobs = await jooble_api.search_jobs(**search_params)
            
            if jobs:
                # Сохраняем результаты в контексте
                context.user_data['search_results'] = jobs
                context.user_data['current_page'] = 0
                
                # Добавляем в историю
                user_manager.add_search_to_history(user_id, search_params, len(jobs))
                
                # Показываем первую страницу результатов
                await self.show_search_results_page(update, context, 0)
            else:
                await query.edit_message_text(
                    "😔 Вакансии не найдены. Попробуйте изменить параметры поиска.",
                    reply_markup=get_search_filters_keyboard()
                )
                
        except Exception as e:
            logger.error(f"Ошибка поиска: {e}")
            await query.edit_message_text(
                "❌ Ошибка при поиске вакансий. Попробуйте позже.",
                reply_markup=get_search_filters_keyboard()
            )
    
    async def show_search_results_page(self, update: Update, context: ContextTypes.DEFAULT_TYPE, page: int):
        """Показать страницу результатов поиска"""
        query = update.callback_query
        
        try:
            jobs = context.user_data.get('search_results', [])
            
            if not jobs:
                await query.answer("❌ Нет результатов для отображения")
                return
            
            start_idx = page * RESULTS_PER_PAGE
            end_idx = start_idx + RESULTS_PER_PAGE
            page_jobs = jobs[start_idx:end_idx]
            
            if not page_jobs:
                await query.answer("❌ Страница не найдена")
                return
            
            # Форматируем результаты
            results_text = job_formatter.format_search_results(page_jobs, page + 1, len(jobs))
            
            # Создаем клавиатуру с пагинацией
            keyboard = self.create_pagination_keyboard(page, len(jobs))
            
            await query.edit_message_text(
                results_text,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=keyboard
            )
            
        except Exception as e:
            logger.error(f"Ошибка отображения результатов: {e}")
            await query.answer("❌ Ошибка отображения результатов")
    
    def create_pagination_keyboard(self, current_page: int, total_jobs: int):
        """Создать клавиатуру с пагинацией"""
        from telegram import InlineKeyboardButton, InlineKeyboardMarkup
        
        total_pages = (total_jobs + RESULTS_PER_PAGE - 1) // RESULTS_PER_PAGE
        keyboard = []
        
        # Кнопки пагинации
        pagination_row = []
        
        if current_page > 0:
            pagination_row.append(InlineKeyboardButton("⬅️ Пред", callback_data=f"page_{current_page - 1}"))
        
        pagination_row.append(InlineKeyboardButton(f"{current_page + 1}/{total_pages}", callback_data="current_page"))
        
        if current_page < total_pages - 1:
            pagination_row.append(InlineKeyboardButton("След ➡️", callback_data=f"page_{current_page + 1}"))
        
        keyboard.append(pagination_row)
        
        # Кнопки действий
        keyboard.append([
            InlineKeyboardButton("🔍 Новый поиск", callback_data="back_to_filters"),
            InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")
        ])
        
        return InlineKeyboardMarkup(keyboard)
    
    async def reset_filters(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Сброс фильтров поиска"""
        query = update.callback_query
        user_id = update.effective_user.id
        
        try:
            # Сбрасываем только фильтры поиска, но оставляем основные данные профиля
            user_manager.update_user_profile(
                user_id,
                min_salary=None,
                max_salary=None,
                employment=None,
                experience=None,
                remote=None
            )
            
            await query.answer("🔄 Фильтры сброшены")
            await self.show_search_filters(update, context)
            
        except Exception as e:
            logger.error(f"Ошибка сброса фильтров: {e}")
            await query.answer("❌ Ошибка сброса фильтров")
    
    async def show_favorites(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать избранные вакансии"""
        query = update.callback_query
        user_id = update.effective_user.id
        
        try:
            favorites = user_manager.get_user_favorites(user_id)
            
            if not favorites:
                text = """
❤️ **Избранные вакансии**

У вас пока нет избранных вакансий.
Добавляйте интересные вакансии в избранное во время поиска!
                """
            else:
                text = f"""
❤️ **Избранные вакансии** ({len(favorites)})

                """
                
                for job in favorites[:5]:  # Показываем первые 5
                    text += f"""
**{job.get('title', 'Неизвестная вакансия')}**
🏢 {job.get('company', 'Неизвестная компания')}
📍 {job.get('location', 'Не указано')}
---
                    """
            
            await query.edit_message_text(
                text,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=get_main_menu_keyboard()
            )
            
        except Exception as e:
            logger.error(f"Ошибка показа избранного: {e}")
            await query.answer("❌ Ошибка загрузки избранного")
    
    async def show_history(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Показать историю поиска"""
        query = update.callback_query
        user_id = update.effective_user.id
        
        try:
            history = user_manager.get_user_search_history(user_id)
            
            if not history:
                text = """
📊 **История поиска**

История поиска пуста.
Начните поиск вакансий, чтобы увидеть статистику!
                """
            else:
                text = f"""
📊 **История поиска** ({len(history)} запросов)

                """
                
                for i, search in enumerate(history[-5:], 1):  # Показываем последние 5
                    text += f"""
**Поиск {i}:**
🔑 {search.get('keywords', 'Не указано')}
📍 {search.get('location', 'Не указано')}
📊 Найдено: {search.get('results_count', 0)} вакансий
---
                    """
            
            await query.edit_message_text(
                text,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=get_main_menu_keyboard()
            )
            
        except Exception as e:
            logger.error(f"Ошибка показа истории: {e}")
            await query.answer("❌ Ошибка загрузки истории")