"""
Модуль для обработки команд бота
"""
import logging
from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes

from user_manager import UserManager
from keyboards import get_main_menu_keyboard, get_profile_settings_keyboard, get_help_keyboard

logger = logging.getLogger(__name__)

# Глобальные объекты
user_manager = UserManager()


class CommandHandlers:
    """Класс для обработки команд бота"""
    
    def __init__(self, user_states):
        self.user_states = user_states
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /start"""
        try:
            user = update.effective_user
            user_id = user.id
            
            # Создаем профиль пользователя
            user_manager.get_user_profile(user_id)
            
            # Очищаем состояние пользователя
            if user_id in self.user_states:
                del self.user_states[user_id]
            
            welcome_text = f"""
🎉 **Добро пожаловать в JobSearch Bot!**

Привет, {user.first_name}! Я помогу тебе найти работу мечты.

🔍 **Что я умею:**
• Искать вакансии по всей России
• Фильтровать по зарплате, опыту, типу занятости
• Сохранять избранные вакансии
• Показывать историю поиска
• Персонализированные рекомендации

💡 **Начни с:**
• Настройки профиля для персонализированного поиска
• Поиска вакансий по ключевым словам
• Просмотра популярных вакансий

🚀 **Новые функции:**
• Лайки и дизлайки вакансий
• Умная система рекомендаций
• Расширенная аналитика поиска

Выбери действие в меню ниже 👇
            """
            
            await update.message.reply_text(
                welcome_text,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=get_main_menu_keyboard()
            )
            
            logger.info(f"Пользователь {user_id} ({user.first_name}) запустил бота")
            
        except Exception as e:
            logger.error(f"Ошибка в команде /start: {e}")
            await update.message.reply_text(
                "❌ Произошла ошибка при запуске бота. Попробуйте еще раз.",
                reply_markup=get_main_menu_keyboard()
            )
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /help"""
        try:
            help_text = """
ℹ️ **Справка по использованию бота**

🔍 **Поиск вакансий:**
• Нажми "🔍 Поиск вакансий"
• Введи ключевые слова (например: "Python разработчик")
• Укажи город (например: "Москва")
• Настрой фильтры по зарплате, опыту и типу занятости
• Начни поиск и просматривай результаты

👤 **Настройка профиля:**
• Заполни ключевые слова - твою специализацию
• Укажи предпочитаемую локацию
• Установи желаемую зарплату
• Выбери тип занятости и требуемый опыт

❤️ **Избранные вакансии:**
• Добавляй интересные вакансии в избранное
• Просматривай сохраненные вакансии
• Отслеживай изменения в избранных вакансиях

📊 **История и аналитика:**
• Просматривай историю поиска
• Анализируй статистику запросов
• Получай персонализированные рекомендации

🆘 **Нужна помощь?**
Используй команду /support для связи с поддержкой.

🔧 **Доступные команды:**
/start - Перезапустить бота
/profile - Настройки профиля
/search - Быстрый поиск
/favorites - Избранные вакансии
/history - История поиска
/stats - Статистика
/clear - Очистить данные
/help - Эта справка
            """
            
            await update.message.reply_text(
                help_text,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=get_help_keyboard()
            )
            
            logger.info(f"Пользователь {update.effective_user.id} запросил справку")
            
        except Exception as e:
            logger.error(f"Ошибка в команде /help: {e}")
            await update.message.reply_text(
                "❌ Ошибка загрузки справки.",
                reply_markup=get_main_menu_keyboard()
            )
    
    async def search_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /search"""
        try:
            user_id = update.effective_user.id
            profile = user_manager.get_user_profile(user_id)
            
            if not profile.get('keywords'):
                await update.message.reply_text(
                    "🔑 Сначала укажите ключевые слова в настройках профиля.",
                    parse_mode=ParseMode.MARKDOWN,
                    reply_markup=get_profile_settings_keyboard()
                )
                return
            
            search_text = f"""
🔍 **Быстрый поиск**

**Ключевые слова:** {profile.get('keywords', 'Не указаны')}
**Локация:** {profile.get('location', 'Любая')}

Используйте кнопки ниже для настройки фильтров и начала поиска.
            """
            
            # Импортируем нужную клавиатуру
            from keyboards import get_search_filters_keyboard
            
            await update.message.reply_text(
                search_text,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=get_search_filters_keyboard()
            )
            
            logger.info(f"Пользователь {user_id} использовал команду быстрого поиска")
            
        except Exception as e:
            logger.error(f"Ошибка в команде /search: {e}")
            await update.message.reply_text(
                "❌ Ошибка быстрого поиска.",
                reply_markup=get_main_menu_keyboard()
            )
    
    async def profile_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /profile"""
        try:
            user_id = update.effective_user.id
            profile = user_manager.get_user_profile(user_id)
            
            # Форматируем информацию о профиле
            profile_text = f"""
👤 **Ваш профиль**

🔑 **Ключевые слова:** {profile.get('keywords', 'Не указаны')}
📍 **Локация:** {profile.get('location', 'Не указана')}
💰 **Зарплата:** {self.format_salary(profile)}
🏢 **Тип занятости:** {self.format_employment(profile.get('employment'))}
📈 **Опыт:** {self.format_experience(profile.get('experience'))}
🏠 **Удаленка:** {self.format_remote(profile.get('remote'))}
🔔 **Уведомления:** {'Включены' if profile.get('notifications', True) else 'Отключены'}

📊 **Статистика:**
• Поисков выполнено: {len(user_manager.get_user_search_history(user_id))}
• Избранных вакансий: {len(user_manager.get_user_favorites(user_id))}
            """
            
            await update.message.reply_text(
                profile_text,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=get_profile_settings_keyboard()
            )
            
            logger.info(f"Пользователь {user_id} просмотрел профиль")
            
        except Exception as e:
            logger.error(f"Ошибка в команде /profile: {e}")
            await update.message.reply_text(
                "❌ Ошибка загрузки профиля.",
                reply_markup=get_main_menu_keyboard()
            )
    
    async def favorites_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /favorites"""
        try:
            user_id = update.effective_user.id
            favorites = user_manager.get_user_favorites(user_id)
            
            if not favorites:
                favorites_text = """
❤️ **Избранные вакансии**

У вас пока нет избранных вакансий.

💡 **Как добавить в избранное:**
1. Найдите интересную вакансию через поиск
2. Нажмите кнопку ❤️ на карточке вакансии
3. Вакансия появится в этом разделе

Начните поиск вакансий, чтобы найти что-то интересное!
                """
            else:
                favorites_text = f"""
❤️ **Избранные вакансии** ({len(favorites)})

                """
                
                for i, job in enumerate(favorites[:10], 1):  # Показываем первые 10
                    favorites_text += f"""
**{i}. {job.get('title', 'Неизвестная вакансия')}**
🏢 {job.get('company', 'Неизвестная компания')}
📍 {job.get('location', 'Не указано')}
💰 {job.get('salary', 'Не указана')}
---
                    """
                
                if len(favorites) > 10:
                    favorites_text += f"\n... и еще {len(favorites) - 10} вакансий"
            
            await update.message.reply_text(
                favorites_text,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=get_main_menu_keyboard()
            )
            
            logger.info(f"Пользователь {user_id} просмотрел избранное ({len(favorites)} вакансий)")
            
        except Exception as e:
            logger.error(f"Ошибка в команде /favorites: {e}")
            await update.message.reply_text(
                "❌ Ошибка загрузки избранного.",
                reply_markup=get_main_menu_keyboard()
            )
    
    async def history_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /history"""
        try:
            user_id = update.effective_user.id
            history = user_manager.get_user_search_history(user_id)
            
            if not history:
                history_text = """
📊 **История поиска**

История поиска пуста.

💡 **Как работает история:**
• Каждый поиск вакансий сохраняется автоматически
• Можно отслеживать эффективность разных запросов
• Анализировать какие ключевые слова работают лучше

Начните поиск вакансий, чтобы увидеть статистику!
                """
            else:
                total_results = sum(search.get('results_count', 0) for search in history)
                
                history_text = f"""
📊 **История поиска**

**Общая статистика:**
• Всего поисков: {len(history)}
• Найдено вакансий: {total_results}
• Среднее за поиск: {total_results // len(history) if history else 0}

**Последние поиски:**
                """
                
                for i, search in enumerate(reversed(history[-10:]), 1):  # Последние 10
                    keywords = search.get('keywords', 'Не указано')
                    location = search.get('location', 'Любая')
                    count = search.get('results_count', 0)
                    
                    history_text += f"""
**{i}. {keywords}**
📍 {location} | 📊 {count} вакансий
---
                    """
            
            await update.message.reply_text(
                history_text,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=get_main_menu_keyboard()
            )
            
            logger.info(f"Пользователь {user_id} просмотрел историю ({len(history)} поисков)")
            
        except Exception as e:
            logger.error(f"Ошибка в команде /history: {e}")
            await update.message.reply_text(
                "❌ Ошибка загрузки истории.",
                reply_markup=get_main_menu_keyboard()
            )
    
    async def stats_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /stats"""
        try:
            user_id = update.effective_user.id
            
            # Собираем статистику
            profile = user_manager.get_user_profile(user_id)
            history = user_manager.get_user_search_history(user_id)
            favorites = user_manager.get_user_favorites(user_id)
            
            total_searches = len(history)
            total_results = sum(search.get('results_count', 0) for search in history)
            total_favorites = len(favorites)
            
            # Анализируем популярные ключевые слова
            all_keywords = []
            for search in history:
                keywords = search.get('keywords', '').lower()
                all_keywords.extend(keywords.split())
            
            # Подсчитываем частоту ключевых слов
            keyword_count = {}
            for word in all_keywords:
                if len(word) > 2:  # Игнорируем короткие слова
                    keyword_count[word] = keyword_count.get(word, 0) + 1
            
            # Топ-3 ключевых слова
            top_keywords = sorted(keyword_count.items(), key=lambda x: x[1], reverse=True)[:3]
            
            stats_text = f"""
📈 **Ваша статистика**

**📊 Общие показатели:**
• Поисков выполнено: {total_searches}
• Вакансий найдено: {total_results}
• В избранном: {total_favorites}
• Среднее за поиск: {total_results // total_searches if total_searches else 0}

**🔑 Популярные ключевые слова:**
            """
            
            if top_keywords:
                for i, (keyword, count) in enumerate(top_keywords, 1):
                    stats_text += f"{i}. {keyword.title()} ({count} раз)\n"
            else:
                stats_text += "Пока нет данных\n"
            
            stats_text += f"""

**📍 Профиль заполнен на:**
            """
            
            # Подсчитываем заполненность профиля
            profile_fields = ['keywords', 'location', 'min_salary', 'employment', 'experience']
            filled_fields = sum(1 for field in profile_fields if profile.get(field))
            completion = (filled_fields / len(profile_fields)) * 100
            
            stats_text += f"{completion:.0f}%\n"
            
            if completion < 100:
                stats_text += "\n💡 Заполните профиль полностью для лучших результатов поиска!"
            
            await update.message.reply_text(
                stats_text,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=get_main_menu_keyboard()
            )
            
            logger.info(f"Пользователь {user_id} просмотрел статистику")
            
        except Exception as e:
            logger.error(f"Ошибка в команде /stats: {e}")
            await update.message.reply_text(
                "❌ Ошибка загрузки статистики.",
                reply_markup=get_main_menu_keyboard()
            )
    
    async def clear_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /clear"""
        try:
            user_id = update.effective_user.id
            
            # Очищаем данные пользователя
            user_manager.clear_user_data(user_id)
            
            # Очищаем состояние
            if user_id in self.user_states:
                del self.user_states[user_id]
            
            await update.message.reply_text(
                "✅ **Данные очищены**\n\n"
                "Все данные профиля, история поиска и избранные вакансии удалены.\n"
                "Теперь вы можете настроить профиль заново.",
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=get_main_menu_keyboard()
            )
            
            logger.info(f"Пользователь {user_id} очистил данные")
            
        except Exception as e:
            logger.error(f"Ошибка в команде /clear: {e}")
            await update.message.reply_text(
                "❌ Ошибка очистки данных.",
                reply_markup=get_main_menu_keyboard()
            )
    
    async def support_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка команды /support"""
        try:
            support_text = """
🆘 **Поддержка**

**Часто задаваемые вопросы:**

❓ **Бот не находит вакансии**
• Попробуйте изменить ключевые слова
• Расширьте географию поиска
• Уберите слишком жесткие фильтры

❓ **Ошибки при поиске**
• Проверьте интернет-соединение
• Перезапустите бота командой /start
• Очистите данные командой /clear

❓ **Проблемы с профилем**
• Убедитесь, что все поля заполнены корректно
• Используйте простые ключевые слова
• Проверьте формат зарплаты

**📧 Связь с разработчиками:**
• Email: support@jobsearchbot.com
• Telegram: @jobsearchbot_support
• GitHub: github.com/jobsearchbot/issues

**💡 Предложения по улучшению:**
Мы всегда рады обратной связи! Пишите нам о проблемах и идеях.
            """
            
            await update.message.reply_text(
                support_text,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=get_main_menu_keyboard()
            )
            
            logger.info(f"Пользователь {update.effective_user.id} запросил поддержку")
            
        except Exception as e:
            logger.error(f"Ошибка в команде /support: {e}")
            await update.message.reply_text(
                "❌ Ошибка загрузки поддержки.",
                reply_markup=get_main_menu_keyboard()
            )
    
    # Вспомогательные методы для форматирования
    def format_salary(self, profile: dict) -> str:
        """Форматирование зарплаты"""
        min_sal = profile.get('min_salary')
        max_sal = profile.get('max_salary')
        
        if min_sal and max_sal:
            return f"{min_sal:,} - {max_sal:,} ₽"
        elif min_sal:
            return f"от {min_sal:,} ₽"
        elif max_sal:
            return f"до {max_sal:,} ₽"
        else:
            return "Не указана"
    
    def format_employment(self, employment: str) -> str:
        """Форматирование типа занятости"""
        employment_map = {
            'full': 'Полная занятость',
            'part': 'Частичная занятость',
            'contract': 'Контракт',
            'intern': 'Стажировка'
        }
        return employment_map.get(employment, 'Не указан')
    
    def format_experience(self, experience: str) -> str:
        """Форматирование опыта"""
        experience_map = {
            'entry': 'Без опыта',
            'junior': 'Junior (1-2 года)',
            'middle': 'Middle (3-5 лет)',
            'senior': 'Senior (5+ лет)'
        }
        return experience_map.get(experience, 'Не указан')
    
    def format_remote(self, remote) -> str:
        """Форматирование удаленной работы"""
        if remote is True:
            return "Только удаленно"
        elif remote is False:
            return "Только в офисе"
        elif remote == 'hybrid':
            return "Гибрид"
        else:
            return "Не важно"