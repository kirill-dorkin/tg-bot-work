"""
Оптимизированные клавиатуры для Telegram бота поиска вакансий
"""
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from typing import List, Dict, Any, Optional


class KeyboardFactory:
    """Фабрика для создания клавиатур с улучшенной логикой"""
    
    @staticmethod
    def get_main_menu_keyboard() -> InlineKeyboardMarkup:
        """Главное меню бота"""
        keyboard = [
            [
                InlineKeyboardButton("🔍 Поиск вакансий", callback_data="search_jobs"),
                InlineKeyboardButton("👤 Профиль", callback_data="profile_settings")
            ],
            [
                InlineKeyboardButton("❤️ Избранное", callback_data="favorites"),
                InlineKeyboardButton("📊 История", callback_data="history")
            ],
            [
                InlineKeyboardButton("❓ Помощь", callback_data="help"),
                InlineKeyboardButton("📈 Статистика", callback_data="stats")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_search_filters_keyboard() -> InlineKeyboardMarkup:
        """Клавиатура для настройки фильтров поиска"""
        keyboard = [
            [
                InlineKeyboardButton("💰 Зарплата", callback_data="salary_filter"),
                InlineKeyboardButton("🏢 Занятость", callback_data="employment_filter")
            ],
            [
                InlineKeyboardButton("📈 Опыт", callback_data="experience_filter"),
                InlineKeyboardButton("🏠 Удаленка", callback_data="remote_filter")
            ],
            [
                InlineKeyboardButton("🔍 Начать поиск", callback_data="start_search"),
                InlineKeyboardButton("🔄 Сбросить", callback_data="reset_filters")
            ],
            [
                InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_salary_keyboard() -> InlineKeyboardMarkup:
        """Клавиатура для настройки зарплаты"""
        keyboard = [
            [
                InlineKeyboardButton("💰 30-50k ₽", callback_data="salary_30_50"),
                InlineKeyboardButton("💰 50-80k ₽", callback_data="salary_50_80")
            ],
            [
                InlineKeyboardButton("💰 80-120k ₽", callback_data="salary_80_120"),
                InlineKeyboardButton("💰 120k+ ₽", callback_data="salary_120_plus")
            ],
            [
                InlineKeyboardButton("✏️ Указать свою", callback_data="salary_custom")
            ],
            [
                InlineKeyboardButton("🔙 К фильтрам", callback_data="back_to_filters"),
                InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_employment_keyboard() -> InlineKeyboardMarkup:
        """Клавиатура для выбора типа занятости"""
        keyboard = [
            [
                InlineKeyboardButton("🏢 Полная", callback_data="employment_full"),
                InlineKeyboardButton("⏰ Частичная", callback_data="employment_part")
            ],
            [
                InlineKeyboardButton("📄 Контракт", callback_data="employment_contract"),
                InlineKeyboardButton("🎓 Стажировка", callback_data="employment_intern")
            ],
            [
                InlineKeyboardButton("🔙 К фильтрам", callback_data="back_to_filters"),
                InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_experience_keyboard() -> InlineKeyboardMarkup:
        """Клавиатура для выбора опыта работы"""
        keyboard = [
            [
                InlineKeyboardButton("🆕 Без опыта", callback_data="experience_entry"),
                InlineKeyboardButton("🌱 Junior (1-2г)", callback_data="experience_junior")
            ],
            [
                InlineKeyboardButton("🌳 Middle (3-5л)", callback_data="experience_middle"),
                InlineKeyboardButton("🏆 Senior (5л+)", callback_data="experience_senior")
            ],
            [
                InlineKeyboardButton("🔙 К фильтрам", callback_data="back_to_filters"),
                InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_remote_keyboard() -> InlineKeyboardMarkup:
        """Клавиатура для выбора формата работы"""
        keyboard = [
            [
                InlineKeyboardButton("🏠 Только удаленно", callback_data="remote_only"),
                InlineKeyboardButton("🏢 Только в офисе", callback_data="remote_office")
            ],
            [
                InlineKeyboardButton("🔄 Гибрид", callback_data="remote_hybrid"),
                InlineKeyboardButton("🤷 Не важно", callback_data="remote_any")
            ],
            [
                InlineKeyboardButton("🔙 К фильтрам", callback_data="back_to_filters"),
                InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_profile_settings_keyboard() -> InlineKeyboardMarkup:
        """Клавиатура для настроек профиля"""
        keyboard = [
            [
                InlineKeyboardButton("🔑 Ключевые слова", callback_data="setting_keywords"),
                InlineKeyboardButton("📍 Локация", callback_data="setting_location")
            ],
            [
                InlineKeyboardButton("💰 Зарплата", callback_data="setting_salary"),
                InlineKeyboardButton("🏢 Занятость", callback_data="setting_employment")
            ],
            [
                InlineKeyboardButton("📈 Опыт", callback_data="setting_experience"),
                InlineKeyboardButton("🏠 Удаленка", callback_data="setting_remote")
            ],
            [
                InlineKeyboardButton("🔔 Уведомления", callback_data="setting_notifications"),
                InlineKeyboardButton("🗑 Очистить данные", callback_data="clear_data")
            ],
            [
                InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_help_keyboard() -> InlineKeyboardMarkup:
        """Клавиатура для помощи"""
        keyboard = [
            [
                InlineKeyboardButton("📖 Как пользоваться", callback_data="help_usage"),
                InlineKeyboardButton("🔍 О фильтрах", callback_data="help_filters")
            ],
            [
                InlineKeyboardButton("💡 Советы", callback_data="help_tips"),
                InlineKeyboardButton("🆘 Поддержка", callback_data="help_support")
            ],
            [
                InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_job_actions_keyboard(job_id: str) -> InlineKeyboardMarkup:
        """Клавиатура для действий с вакансией"""
        keyboard = [
            [
                InlineKeyboardButton("👍 Лайк", callback_data=f"like_{job_id}"),
                InlineKeyboardButton("👎 Дизлайк", callback_data=f"dislike_{job_id}")
            ],
            [
                InlineKeyboardButton("❤️ В избранное", callback_data=f"favorite_{job_id}"),
                InlineKeyboardButton("📄 Подробнее", callback_data=f"details_{job_id}")
            ],
            [
                InlineKeyboardButton("📤 Поделиться", callback_data=f"share_{job_id}"),
                InlineKeyboardButton("🚀 Откликнуться", callback_data=f"apply_{job_id}")
            ],
            [
                InlineKeyboardButton("🔙 К результатам", callback_data="back_to_results"),
                InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_pagination_keyboard(current_page: int, total_pages: int, 
                              results_count: int = 0) -> InlineKeyboardMarkup:
        """Улучшенная клавиатура для пагинации"""
        keyboard = []
        
        # Строка с навигацией по страницам
        nav_row = []
        
        # Кнопка "Первая страница"
        if current_page > 1:
            nav_row.append(InlineKeyboardButton("⏪ Первая", callback_data="page_0"))
        
        # Кнопка "Предыдущая"
        if current_page > 0:
            nav_row.append(InlineKeyboardButton("⬅️ Пред", callback_data=f"page_{current_page - 1}"))
        
        # Текущая страница
        nav_row.append(InlineKeyboardButton(
            f"📄 {current_page + 1}/{total_pages}", 
            callback_data="current_page"
        ))
        
        # Кнопка "Следующая"
        if current_page < total_pages - 1:
            nav_row.append(InlineKeyboardButton("След ➡️", callback_data=f"page_{current_page + 1}"))
        
        # Кнопка "Последняя страница"
        if current_page < total_pages - 2:
            nav_row.append(InlineKeyboardButton("Последняя ⏩", callback_data=f"page_{total_pages - 1}"))
        
        keyboard.append(nav_row)
        
        # Строка с быстрым переходом (если много страниц)
        if total_pages > 10:
            quick_nav = []
            # Переход на страницы: 5, 10, 25, 50 и т.д.
            for jump in [5, 10, 25, 50]:
                if jump < total_pages and abs(current_page - jump) > 2:
                    quick_nav.append(InlineKeyboardButton(f"→{jump}", callback_data=f"page_{jump - 1}"))
            if quick_nav:
                keyboard.append(quick_nav)
        
        # Строка с действиями
        actions_row = [
            InlineKeyboardButton("🔍 Новый поиск", callback_data="back_to_filters"),
            InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")
        ]
        keyboard.append(actions_row)
        
        # Информационная строка
        if results_count > 0:
            info_row = [
                InlineKeyboardButton(f"📊 Всего: {results_count}", callback_data="results_info")
            ]
            keyboard.append(info_row)
        
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_back_to_profile_keyboard() -> InlineKeyboardMarkup:
        """Клавиатура для возврата к настройкам профиля"""
        keyboard = [
            [
                InlineKeyboardButton("🔙 К настройкам профиля", callback_data="back_to_profile")
            ],
            [
                InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_back_to_filters_keyboard() -> InlineKeyboardMarkup:
        """Клавиатура для возврата к фильтрам поиска"""
        keyboard = [
            [
                InlineKeyboardButton("🔙 К фильтрам поиска", callback_data="back_to_filters")
            ],
            [
                InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_confirm_clear_keyboard() -> InlineKeyboardMarkup:
        """Клавиатура для подтверждения очистки данных"""
        keyboard = [
            [
                InlineKeyboardButton("✅ Да, очистить", callback_data="confirm_clear_data"),
                InlineKeyboardButton("❌ Отмена", callback_data="back_to_profile")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_favorites_management_keyboard() -> InlineKeyboardMarkup:
        """Клавиатура для управления избранным"""
        keyboard = [
            [
                InlineKeyboardButton("📋 Все избранные", callback_data="favorites_all"),
                InlineKeyboardButton("🗂 По категориям", callback_data="favorites_categories")
            ],
            [
                InlineKeyboardButton("📊 Статистика", callback_data="favorites_stats"),
                InlineKeyboardButton("🗑 Очистить все", callback_data="favorites_clear_all")
            ],
            [
                InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_job_card_keyboard(job_id: str, is_favorited: bool = False, 
                            show_navigation: bool = True) -> InlineKeyboardMarkup:
        """Улучшенная клавиатура для карточки вакансии"""
        keyboard = []
        
        # Основные действия
        main_actions = [
            InlineKeyboardButton("👍 Лайк", callback_data=f"like_{job_id}"),
            InlineKeyboardButton("👎 Дизлайк", callback_data=f"dislike_{job_id}")
        ]
        keyboard.append(main_actions)
        
        # Избранное и детали
        fav_details = []
        if is_favorited:
            fav_details.append(InlineKeyboardButton("💔 Убрать из избранного", callback_data=f"unfavorite_{job_id}"))
        else:
            fav_details.append(InlineKeyboardButton("❤️ В избранное", callback_data=f"favorite_{job_id}"))
        
        fav_details.append(InlineKeyboardButton("📄 Подробнее", callback_data=f"details_{job_id}"))
        keyboard.append(fav_details)
        
        # Дополнительные действия
        extra_actions = [
            InlineKeyboardButton("📤 Поделиться", callback_data=f"share_{job_id}"),
            InlineKeyboardButton("🚀 Откликнуться", callback_data=f"apply_{job_id}")
        ]
        keyboard.append(extra_actions)
        
        # Навигация (если нужна)
        if show_navigation:
            nav_actions = [
                InlineKeyboardButton("🔙 К результатам", callback_data="back_to_results"),
                InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")
            ]
            keyboard.append(nav_actions)
        
        return InlineKeyboardMarkup(keyboard)
    
    @staticmethod
    def get_search_suggestions_keyboard(suggestions: List[str]) -> InlineKeyboardMarkup:
        """Клавиатура с предложениями для поиска"""
        keyboard = []
        
        # Добавляем предложения по 2 в ряд
        for i in range(0, len(suggestions), 2):
            row = []
            for j in range(2):
                if i + j < len(suggestions):
                    suggestion = suggestions[i + j]
                    row.append(InlineKeyboardButton(
                        f"💡 {suggestion}", 
                        callback_data=f"suggestion_{suggestion}"
                    ))
            keyboard.append(row)
        
        # Кнопки управления
        keyboard.append([
            InlineKeyboardButton("🔄 Обновить предложения", callback_data="refresh_suggestions"),
            InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")
        ])
        
        return InlineKeyboardMarkup(keyboard)


# Для обратной совместимости создаем функции-обертки
def get_main_menu_keyboard():
    return KeyboardFactory.get_main_menu_keyboard()

def get_search_filters_keyboard():
    return KeyboardFactory.get_search_filters_keyboard()

def get_salary_keyboard():
    return KeyboardFactory.get_salary_keyboard()

def get_employment_keyboard():
    return KeyboardFactory.get_employment_keyboard()

def get_experience_keyboard():
    return KeyboardFactory.get_experience_keyboard()

def get_remote_keyboard():
    return KeyboardFactory.get_remote_keyboard()

def get_profile_settings_keyboard():
    return KeyboardFactory.get_profile_settings_keyboard()

def get_help_keyboard():
    return KeyboardFactory.get_help_keyboard()

def get_job_actions_keyboard(job_id: str):
    return KeyboardFactory.get_job_actions_keyboard(job_id)

def get_back_to_profile_keyboard():
    return KeyboardFactory.get_back_to_profile_keyboard()

def get_back_to_filters_keyboard():
    return KeyboardFactory.get_back_to_filters_keyboard()

def get_confirm_clear_keyboard():
    return KeyboardFactory.get_confirm_clear_keyboard()