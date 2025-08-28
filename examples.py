#!/usr/bin/env python3
"""
Примеры использования JobSearch Bot API и функций
"""

import asyncio
import json
from typing import Dict, List, Any

# Импортируем модули бота
from jooble_api import JoobleAPI
from cache_manager import CacheManager
from user_manager import UserManager
from job_formatter import JobFormatter


def example_jooble_api_usage():
    """Пример использования API Jooble"""
    print("🔍 Пример использования API Jooble")
    print("=" * 50)
    
    # Создаем экземпляр API
    api = JoobleAPI()
    
    # Пример поиска вакансий
    print("\n1. Поиск вакансий Python разработчика в Москве:")
    results = api.search_jobs(
        keywords="Python разработчик",
        location="Москва",
        salary_min=80000,
        salary_max=150000,
        experience="middle",
        employment_type="full-time",
        remote=True,
        limit=5
    )
    
    if 'error' not in results:
        jobs = results.get('jobs', [])
        print(f"Найдено вакансий: {len(jobs)}")
        
        for i, job in enumerate(jobs[:3], 1):
            print(f"\n{i}. {job.get('title', 'Без названия')}")
            print(f"   Компания: {job.get('company', 'Не указана')}")
            print(f"   Локация: {job.get('location', 'Не указана')}")
            print(f"   Зарплата: {job.get('salary', 'Не указана')}")
    else:
        print(f"Ошибка: {results['error']}")
    
    # Пример получения типов занятости
    print("\n2. Доступные типы занятости:")
    employment_types = api.get_employment_types()
    for emp_type in employment_types:
        print(f"   - {emp_type}")
    
    # Пример получения уровней опыта
    print("\n3. Доступные уровни опыта:")
    experience_levels = api.get_experience_levels()
    for exp_level in experience_levels:
        print(f"   - {exp_level}")


def example_cache_usage():
    """Пример использования кэша"""
    print("\n🗄️ Пример использования кэша")
    print("=" * 50)
    
    # Создаем экземпляр кэша
    cache = CacheManager()
    
    # Пример сохранения данных
    print("\n1. Сохранение данных в кэш:")
    test_data = {
        "user_id": 12345,
        "search_results": ["job1", "job2", "job3"],
        "timestamp": "2024-01-01 12:00:00"
    }
    
    success = cache.set("search_results", test_data, user_id=12345, keywords="Python")
    print(f"   Данные сохранены: {success}")
    
    # Пример получения данных
    print("\n2. Получение данных из кэша:")
    cached_data = cache.get("search_results", user_id=12345, keywords="Python")
    if cached_data:
        print(f"   Найдены данные: {cached_data}")
    else:
        print("   Данные не найдены")
    
    # Пример удаления данных
    print("\n3. Удаление данных из кэша:")
    deleted = cache.delete("search_results", user_id=12345, keywords="Python")
    print(f"   Данные удалены: {deleted}")


def example_user_manager_usage():
    """Пример использования менеджера пользователей"""
    print("\n👤 Пример использования менеджера пользователей")
    print("=" * 50)
    
    # Создаем экземпляр менеджера
    user_mgr = UserManager()
    
    # Пример создания профиля
    print("\n1. Создание профиля пользователя:")
    user_id = 12345
    profile = user_mgr.get_user_profile(user_id)
    print(f"   Профиль создан: {profile['user_id']}")
    
    # Пример обновления профиля
    print("\n2. Обновление профиля:")
    updated = user_mgr.update_user_profile(
        user_id,
        keywords="Python, Django, FastAPI",
        location="Москва",
        salary_min=100000,
        salary_max=200000,
        experience="middle",
        employment_type="full-time",
        remote=True
    )
    print(f"   Профиль обновлен: {updated}")
    
    # Пример получения обновленного профиля
    updated_profile = user_mgr.get_user_profile(user_id)
    print(f"   Ключевые слова: {updated_profile['keywords']}")
    print(f"   Локация: {updated_profile['location']}")
    print(f"   Зарплата: {updated_profile['salary_min']} - {updated_profile['salary_max']} ₽")
    
    # Пример добавления в избранное
    print("\n3. Добавление вакансии в избранное:")
    job_data = {
        "id": "job123",
        "title": "Python Developer",
        "company": "TechCorp",
        "location": "Москва",
        "salary": "120,000 ₽"
    }
    
    added = user_mgr.add_to_favorites(user_id, "job123", job_data)
    print(f"   Вакансия добавлена в избранное: {added}")
    
    # Пример получения избранного
    favorites = user_mgr.get_user_favorites(user_id)
    print(f"   Количество избранных вакансий: {len(favorites)}")
    
    # Пример добавления в историю поиска
    print("\n4. Добавление поиска в историю:")
    search_params = {
        "keywords": "Python разработчик",
        "location": "Москва",
        "salary_min": 100000,
        "salary_max": 200000
    }
    
    history_added = user_mgr.add_search_to_history(user_id, search_params)
    print(f"   Поиск добавлен в историю: {history_added}")
    
    # Пример получения истории
    history = user_mgr.get_user_search_history(user_id)
    print(f"   Количество поисков в истории: {len(history)}")


def example_job_formatter_usage():
    """Пример использования форматировщика вакансий"""
    print("\n📝 Пример использования форматировщика вакансий")
    print("=" * 50)
    
    # Пример вакансии
    sample_job = {
        "id": "job123",
        "title": "Senior Python Developer",
        "company": "TechCorp",
        "location": "Москва",
        "salary": {
            "min": 150000,
            "max": 250000,
            "currency": "₽"
        },
        "employment_type": "full-time",
        "experience": "senior",
        "remote": "hybrid",
        "description": "Мы ищем опытного Python разработчика для работы над высоконагруженными проектами.",
        "requirements": [
            "Опыт работы с Python 3.8+",
            "Знание Django/FastAPI",
            "Опыт с PostgreSQL/Redis",
            "Понимание микросервисной архитектуры"
        ],
        "benefits": [
            "Конкурентная зарплата",
            "Удаленная работа",
            "Медицинская страховка",
            "Обучение и конференции"
        ]
    }
    
    # Пример форматирования для списка
    print("\n1. Форматирование для списка вакансий:")
    formatted_listing = JobFormatter.format_job_listing(sample_job)
    print(formatted_listing)
    
    # Пример детального форматирования
    print("\n2. Детальное форматирование вакансии:")
    formatted_details = JobFormatter.format_job_details(sample_job)
    print(formatted_details)
    
    # Пример форматирования результатов поиска
    print("\n3. Форматирование результатов поиска:")
    jobs_list = [sample_job, sample_job, sample_job]  # Дублируем для примера
    formatted_results = JobFormatter.format_search_results(jobs_list, 1, 3)
    print(formatted_results)
    
    # Пример форматирования фильтров
    print("\n4. Форматирование сводки фильтров:")
    filters = {
        "keywords": "Python разработчик",
        "location": "Москва",
        "salary_min": 100000,
        "salary_max": 200000,
        "experience": "senior",
        "employment_type": "full-time",
        "remote": "hybrid"
    }
    
    filters_summary = JobFormatter.format_filters_summary(filters)
    print(filters_summary)
    
    # Пример очистки текста
    print("\n5. Очистка HTML-текста:")
    html_text = "<p>Это <strong>HTML</strong> текст с <a href='#'>ссылками</a> и тегами</p>"
    cleaned_text = JobFormatter.clean_text(html_text)
    print(f"Исходный: {html_text}")
    print(f"Очищенный: {cleaned_text}")


def example_search_scenarios():
    """Примеры различных сценариев поиска"""
    print("\n🔍 Примеры различных сценариев поиска")
    print("=" * 50)
    
    api = JoobleAPI()
    
    # Сценарий 1: Поиск junior разработчика
    print("\n1. Поиск junior Python разработчика в Санкт-Петербурге:")
    junior_results = api.search_jobs(
        keywords="Python разработчик",
        location="Санкт-Петербург",
        experience="junior",
        salary_min=60000,
        salary_max=100000,
        employment_type="full-time"
    )
    
    if 'error' not in junior_results:
        jobs = junior_results.get('jobs', [])
        print(f"   Найдено вакансий: {len(jobs)}")
        if jobs:
            job = jobs[0]
            print(f"   Пример: {job.get('title')} в {job.get('company')}")
    
    # Сценарий 2: Поиск удаленной работы
    print("\n2. Поиск удаленной работы Data Scientist:")
    remote_results = api.search_jobs(
        keywords="Data Scientist",
        remote=True,
        salary_min=120000,
        employment_type="full-time"
    )
    
    if 'error' not in remote_results:
        jobs = remote_results.get('jobs', [])
        print(f"   Найдено вакансий: {len(jobs)}")
        if jobs:
            job = jobs[0]
            print(f"   Пример: {job.get('title')} в {job.get('company')}")
    
    # Сценарий 3: Поиск контрактной работы
    print("\n3. Поиск контрактной работы Frontend разработчика:")
    contract_results = api.search_jobs(
        keywords="Frontend разработчик",
        employment_type="contract",
        location="Москва"
    )
    
    if 'error' not in contract_results:
        jobs = contract_results.get('jobs', [])
        print(f"   Найдено вакансий: {len(jobs)}")
        if jobs:
            job = jobs[0]
            print(f"   Пример: {job.get('title')} в {job.get('company')}")


def main():
    """Главная функция для запуска примеров"""
    print("🚀 JobSearch Bot - Примеры использования")
    print("=" * 60)
    
    try:
        # Запускаем все примеры
        example_jooble_api_usage()
        example_cache_usage()
        example_user_manager_usage()
        example_job_formatter_usage()
        example_search_scenarios()
        
        print("\n✅ Все примеры выполнены успешно!")
        print("\n💡 Теперь вы можете запустить бота командой:")
        print("   python run.py")
        print("   или")
        print("   python bot.py")
        
    except Exception as e:
        print(f"\n❌ Ошибка при выполнении примеров: {e}")
        print("Убедитесь, что все зависимости установлены и API ключи настроены.")


if __name__ == "__main__":
    main() 