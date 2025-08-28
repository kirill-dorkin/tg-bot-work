from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from typing import List, Dict, Any


def get_main_menu_keyboard() -> ReplyKeyboardMarkup:
    """Главное меню бота"""
    keyboard = [
        [KeyboardButton("🔍 Поиск вакансий"), KeyboardButton("⚙️ Настройки профиля")],
        [KeyboardButton("❤️ Избранное"), KeyboardButton("📚 История поиска")],
        [KeyboardButton("ℹ️ Помощь"), KeyboardButton("📊 Статистика")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=False)


def get_search_filters_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для настройки фильтров поиска"""
    keyboard = [
        [
            InlineKeyboardButton("💰 Зарплата", callback_data="filter_salary"),
            InlineKeyboardButton("🏢 Тип занятости", callback_data="filter_employment")
        ],
        [
            InlineKeyboardButton("📈 Опыт работы", callback_data="filter_experience"),
            InlineKeyboardButton("🏠 Удаленная работа", callback_data="filter_remote")
        ],
        [
            InlineKeyboardButton("🔍 Начать поиск", callback_data="start_search"),
            InlineKeyboardButton("❌ Сбросить фильтры", callback_data="reset_filters")
        ],
        [
            InlineKeyboardButton("🔙 Главное меню", callback_data="main_menu")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_salary_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для настройки зарплаты"""
    keyboard = [
        [
            InlineKeyboardButton("30,000 - 50,000 ₽", callback_data="salary_30_50"),
            InlineKeyboardButton("50,000 - 80,000 ₽", callback_data="salary_50_80")
        ],
        [
            InlineKeyboardButton("80,000 - 120,000 ₽", callback_data="salary_80_120"),
            InlineKeyboardButton("120,000+ ₽", callback_data="salary_120_plus")
        ],
        [
            InlineKeyboardButton("💵 Указать вручную", callback_data="salary_custom"),
            InlineKeyboardButton("🔙 К фильтрам", callback_data="back_to_filters")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_employment_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для выбора типа занятости"""
    keyboard = [
        [
            InlineKeyboardButton("👔 Полная занятость", callback_data="employment_full"),
            InlineKeyboardButton("⏰ Частичная занятость", callback_data="employment_part")
        ],
        [
            InlineKeyboardButton("📋 Контракт", callback_data="employment_contract"),
            InlineKeyboardButton("🎓 Стажировка", callback_data="employment_internship")
        ],
        [
            InlineKeyboardButton("🔙 К фильтрам", callback_data="back_to_filters")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_experience_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для выбора опыта работы"""
    keyboard = [
        [
            InlineKeyboardButton("🆕 Без опыта", callback_data="experience_entry"),
            InlineKeyboardButton("👶 Junior", callback_data="experience_junior")
        ],
        [
            InlineKeyboardButton("👨‍💻 Middle", callback_data="experience_middle"),
            InlineKeyboardButton("👴 Senior", callback_data="experience_senior")
        ],
        [
            InlineKeyboardButton("🔙 К фильтрам", callback_data="back_to_filters")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_remote_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для выбора удаленной работы"""
    keyboard = [
        [
            InlineKeyboardButton("🏠 Только удаленно", callback_data="remote_only"),
            InlineKeyboardButton("🏢 Только в офисе", callback_data="remote_office")
        ],
        [
            InlineKeyboardButton("🔄 Гибрид", callback_data="remote_hybrid"),
            InlineKeyboardButton("❓ Не важно", callback_data="remote_any")
        ],
        [
            InlineKeyboardButton("🔙 К фильтрам", callback_data="back_to_filters")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_job_actions_keyboard(job_id: str, page: int = 1, total_pages: int = 1) -> InlineKeyboardMarkup:
    """Клавиатура для действий с вакансией"""
    keyboard = [
        [
            InlineKeyboardButton("❤️ В избранное", callback_data=f"favorite_{job_id}"),
            InlineKeyboardButton("📤 Поделиться", callback_data=f"share_{job_id}")
        ],
        [
            InlineKeyboardButton("🔗 Открыть", callback_data=f"open_{job_id}"),
            InlineKeyboardButton("📝 Подробнее", callback_data=f"details_{job_id}")
        ]
    ]
    
    # Добавляем навигацию по страницам
    if total_pages > 1:
        nav_row = []
        if page > 1:
            nav_row.append(InlineKeyboardButton("⬅️", callback_data=f"page_{page-1}"))
        nav_row.append(InlineKeyboardButton(f"{page}/{total_pages}", callback_data="current_page"))
        if page < total_pages:
            nav_row.append(InlineKeyboardButton("➡️", callback_data=f"page_{page+1}"))
        keyboard.append(nav_row)
    
    keyboard.append([InlineKeyboardButton("🔙 К результатам", callback_data="back_to_results")])
    keyboard.append([InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")])
    
    return InlineKeyboardMarkup(keyboard)


def get_profile_settings_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для настроек профиля"""
    keyboard = [
        [
            InlineKeyboardButton("🔑 Ключевые слова", callback_data="setting_keywords"),
            InlineKeyboardButton("📍 Локация", callback_data="setting_location")
        ],
        [
            InlineKeyboardButton("💰 Зарплата", callback_data="setting_salary"),
            InlineKeyboardButton("🏢 Тип занятости", callback_data="setting_employment")
        ],
        [
            InlineKeyboardButton("📈 Опыт", callback_data="setting_experience"),
            InlineKeyboardButton("🏠 Удаленная работа", callback_data="setting_remote")
        ],
        [
            InlineKeyboardButton("🔔 Уведомления", callback_data="setting_notifications"),
            InlineKeyboardButton("🗑️ Очистить данные", callback_data="clear_data")
        ],
        [
            InlineKeyboardButton("🔙 Главное меню", callback_data="main_menu")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_help_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для помощи"""
    keyboard = [
        [
            InlineKeyboardButton("📖 Как пользоваться", callback_data="help_usage"),
            InlineKeyboardButton("🔍 Фильтры поиска", callback_data="help_filters")
        ],
        [
            InlineKeyboardButton("💡 Советы", callback_data="help_tips"),
            InlineKeyboardButton("📞 Поддержка", callback_data="help_support")
        ],
        [
            InlineKeyboardButton("🔙 Главное меню", callback_data="main_menu")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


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


def get_confirm_clear_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для подтверждения очистки данных"""
    keyboard = [
        [
            InlineKeyboardButton("✅ Да, очистить", callback_data="confirm_clear_data"),
            InlineKeyboardButton("❌ Отмена", callback_data="back_to_profile")
        ]
    ]
    return InlineKeyboardMarkup(keyboard) 