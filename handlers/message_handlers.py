"""
Модуль для обработки текстовых сообщений
"""
import logging
import re
from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes

from user_manager import UserManager
from keyboards import get_back_to_profile_keyboard, get_back_to_filters_keyboard, get_main_menu_keyboard

logger = logging.getLogger(__name__)

# Глобальные объекты
user_manager = UserManager()


class MessageHandlers:
    """Класс для обработки текстовых сообщений"""
    
    def __init__(self, user_states):
        self.user_states = user_states
    
    async def handle_text_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка текстовых сообщений"""
        user_id = update.effective_user.id
        text = update.message.text.strip()
        
        try:
            # Проверяем состояние пользователя
            user_state = self.user_states.get(user_id, {})
            action = user_state.get('action')
            
            if action == 'waiting_keywords':
                await self.handle_keywords_input(update, context, text)
            elif action == 'waiting_location':
                await self.handle_location_input(update, context, text)
            elif action == 'waiting_salary':
                await self.handle_salary_input(update, context, text)
            else:
                # Обработка обычных сообщений без состояния
                await self.handle_general_message(update, context, text)
                
        except Exception as e:
            logger.error(f"Ошибка обработки сообщения: {e}")
            await update.message.reply_text(
                "❌ Произошла ошибка при обработке сообщения.",
                reply_markup=get_main_menu_keyboard()
            )
    
    async def handle_keywords_input(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Обработка ввода ключевых слов"""
        user_id = update.effective_user.id
        
        try:
            # Валидация ключевых слов
            if len(text) < 2:
                await update.message.reply_text(
                    "❌ Ключевые слова слишком короткие. Введите минимум 2 символа.",
                    reply_markup=get_back_to_profile_keyboard()
                )
                return
            
            if len(text) > 100:
                await update.message.reply_text(
                    "❌ Ключевые слова слишком длинные. Максимум 100 символов.",
                    reply_markup=get_back_to_profile_keyboard()
                )
                return
            
            # Сохраняем ключевые слова
            user_manager.update_user_profile(user_id, keywords=text)
            
            # Очищаем состояние
            if user_id in self.user_states:
                del self.user_states[user_id]
            
            await update.message.reply_text(
                f"✅ Ключевые слова сохранены: **{text}**",
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=get_back_to_profile_keyboard()
            )
            
        except Exception as e:
            logger.error(f"Ошибка сохранения ключевых слов: {e}")
            await update.message.reply_text(
                "❌ Ошибка сохранения ключевых слов.",
                reply_markup=get_back_to_profile_keyboard()
            )
    
    async def handle_location_input(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Обработка ввода локации"""
        user_id = update.effective_user.id
        
        try:
            # Валидация локации
            if len(text) < 2:
                await update.message.reply_text(
                    "❌ Название локации слишком короткое. Введите минимум 2 символа.",
                    reply_markup=get_back_to_profile_keyboard()
                )
                return
            
            if len(text) > 50:
                await update.message.reply_text(
                    "❌ Название локации слишком длинное. Максимум 50 символов.",
                    reply_markup=get_back_to_profile_keyboard()
                )
                return
            
            # Очистка и нормализация локации
            location = self.normalize_location(text)
            
            # Сохраняем локацию
            user_manager.update_user_profile(user_id, location=location)
            
            # Очищаем состояние
            if user_id in self.user_states:
                del self.user_states[user_id]
            
            await update.message.reply_text(
                f"✅ Локация сохранена: **{location}**",
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=get_back_to_profile_keyboard()
            )
            
        except Exception as e:
            logger.error(f"Ошибка сохранения локации: {e}")
            await update.message.reply_text(
                "❌ Ошибка сохранения локации.",
                reply_markup=get_back_to_profile_keyboard()
            )
    
    async def handle_salary_input(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Обработка ввода зарплаты"""
        user_id = update.effective_user.id
        
        try:
            # Парсим зарплату
            salary_data = self.parse_salary(text)
            
            if not salary_data:
                await update.message.reply_text(
                    "❌ Неверный формат зарплаты. Используйте:\n"
                    "• от 50000\n"
                    "• до 100000\n"
                    "• 50000-100000",
                    reply_markup=get_back_to_profile_keyboard()
                )
                return
            
            # Сохраняем зарплату
            user_manager.update_user_profile(user_id, **salary_data)
            
            # Очищаем состояние
            if user_id in self.user_states:
                del self.user_states[user_id]
            
            # Формируем сообщение об успехе
            success_msg = "✅ Зарплата сохранена: "
            if salary_data.get('min_salary'):
                success_msg += f"от {salary_data['min_salary']:,} ₽"
            if salary_data.get('max_salary'):
                if salary_data.get('min_salary'):
                    success_msg += f" до {salary_data['max_salary']:,} ₽"
                else:
                    success_msg += f"до {salary_data['max_salary']:,} ₽"
            
            # Определяем, откуда пришел запрос
            if user_id in self.user_states and self.user_states[user_id].get('from') == 'filters':
                keyboard = get_back_to_filters_keyboard()
            else:
                keyboard = get_back_to_profile_keyboard()
            
            await update.message.reply_text(
                success_msg,
                reply_markup=keyboard
            )
            
        except Exception as e:
            logger.error(f"Ошибка сохранения зарплаты: {e}")
            await update.message.reply_text(
                "❌ Ошибка сохранения зарплаты.",
                reply_markup=get_back_to_profile_keyboard()
            )
    
    async def handle_general_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Обработка обычных сообщений"""
        try:
            # Простой поиск по ключевым словам
            if any(keyword in text.lower() for keyword in ['поиск', 'найти', 'работа', 'вакансия']):
                await update.message.reply_text(
                    "🔍 Для поиска вакансий используйте кнопку \"🔍 Поиск вакансий\" в главном меню.",
                    reply_markup=get_main_menu_keyboard()
                )
            elif any(keyword in text.lower() for keyword in ['профиль', 'настройки', 'настроить']):
                await update.message.reply_text(
                    "👤 Для настройки профиля используйте кнопку \"👤 Настройки профиля\" в главном меню.",
                    reply_markup=get_main_menu_keyboard()
                )
            elif any(keyword in text.lower() for keyword in ['помощь', 'справка', 'как']):
                await update.message.reply_text(
                    "❓ Для получения помощи используйте кнопку \"❓ Помощь\" в главном меню.",
                    reply_markup=get_main_menu_keyboard()
                )
            else:
                await update.message.reply_text(
                    "🤖 Используйте кнопки меню для навигации по боту.",
                    reply_markup=get_main_menu_keyboard()
                )
                
        except Exception as e:
            logger.error(f"Ошибка обработки общего сообщения: {e}")
            await update.message.reply_text(
                "❌ Произошла ошибка.",
                reply_markup=get_main_menu_keyboard()
            )
    
    def normalize_location(self, location: str) -> str:
        """Нормализация локации"""
        try:
            # Убираем лишние пробелы и приводим к правильному регистру
            location = location.strip()
            
            # Словарь сокращений и их полных форм
            location_map = {
                'спб': 'Санкт-Петербург',
                'питер': 'Санкт-Петербург',
                'мск': 'Москва',
                'екб': 'Екатеринбург',
                'нск': 'Новосибирск',
                'ннов': 'Нижний Новгород',
                'удаленно': 'Удаленная работа',
                'remote': 'Удаленная работа'
            }
            
            location_lower = location.lower()
            
            # Проверяем сокращения
            for abbr, full_name in location_map.items():
                if abbr in location_lower:
                    return full_name
            
            # Приводим к правильному регистру
            return location.title()
            
        except Exception as e:
            logger.error(f"Ошибка нормализации локации: {e}")
            return location
    
    def parse_salary(self, text: str) -> dict:
        """Парсинг зарплаты из текста"""
        try:
            # Убираем все лишнее и оставляем только цифры, дефисы и слова "от", "до"
            clean_text = re.sub(r'[^\d\-а-яё\s]', '', text.lower())
            
            # Паттерны для разных форматов
            patterns = [
                # Диапазон: 50000-100000 или 50 000 - 100 000
                r'(\d+)\s*[-–]\s*(\d+)',
                # От X: от 50000
                r'от\s+(\d+)',
                # До X: до 100000
                r'до\s+(\d+)',
                # Только число: 50000
                r'^(\d+)$'
            ]
            
            for pattern in patterns:
                match = re.search(pattern, clean_text)
                if match:
                    if pattern == patterns[0]:  # Диапазон
                        min_sal = int(match.group(1))
                        max_sal = int(match.group(2))
                        # Проверяем правильность диапазона
                        if min_sal > max_sal:
                            min_sal, max_sal = max_sal, min_sal
                        return {'min_salary': min_sal, 'max_salary': max_sal}
                    elif pattern == patterns[1]:  # От X
                        return {'min_salary': int(match.group(1)), 'max_salary': None}
                    elif pattern == patterns[2]:  # До X
                        return {'min_salary': None, 'max_salary': int(match.group(1))}
                    elif pattern == patterns[3]:  # Только число
                        salary = int(match.group(1))
                        # Если число меньше 10000, считаем его минимальной зарплатой
                        # Если больше - диапазоном от 0 до указанной суммы
                        if salary < 10000:
                            return {'min_salary': salary * 1000, 'max_salary': None}
                        else:
                            return {'min_salary': None, 'max_salary': salary}
            
            return None
            
        except Exception as e:
            logger.error(f"Ошибка парсинга зарплаты: {e}")
            return None
    
    def clear_user_state(self, user_id: int):
        """Очистить состояние пользователя"""
        if user_id in self.user_states:
            del self.user_states[user_id]