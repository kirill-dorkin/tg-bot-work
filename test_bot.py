#!/usr/bin/env python3
"""
Тесты для JobSearch Bot
"""

import unittest
import sys
import os
from unittest.mock import Mock, patch, MagicMock

# Добавляем текущую директорию в путь
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from jooble_api import JoobleAPI
from cache_manager import CacheManager
from user_manager import UserManager
from job_formatter import JobFormatter


class TestJoobleAPI(unittest.TestCase):
    """Тесты для API Jooble"""
    
    def setUp(self):
        """Настройка перед каждым тестом"""
        self.api = JoobleAPI()
    
    def test_employment_types(self):
        """Тест получения типов занятости"""
        types = self.api.get_employment_types()
        self.assertIsInstance(types, list)
        self.assertIn('full-time', types)
        self.assertIn('part-time', types)
        self.assertIn('contract', types)
    
    def test_experience_levels(self):
        """Тест получения уровней опыта"""
        levels = self.api.get_experience_levels()
        self.assertIsInstance(levels, list)
        self.assertIn('junior', levels)
        self.assertIn('middle', levels)
        self.assertIn('senior', levels)
    
    @patch('requests.Session.post')
    def test_search_jobs_success(self, mock_post):
        """Тест успешного поиска вакансий"""
        # Мокаем успешный ответ
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'jobs': [
                {
                    'id': 'job1',
                    'title': 'Python Developer',
                    'company': 'TechCorp',
                    'location': 'Moscow'
                }
            ]
        }
        mock_post.return_value = mock_response
        
        results = self.api.search_jobs(keywords='Python', location='Moscow')
        
        self.assertNotIn('error', results)
        self.assertIn('jobs', results)
        self.assertEqual(len(results['jobs']), 1)
        self.assertEqual(results['jobs'][0]['title'], 'Python Developer')
    
    @patch('requests.Session.post')
    def test_search_jobs_error(self, mock_post):
        """Тест обработки ошибки поиска"""
        # Мокаем ответ с ошибкой
        mock_response = Mock()
        mock_response.status_code = 500
        mock_response.text = 'Internal Server Error'
        mock_post.return_value = mock_response
        
        results = self.api.search_jobs(keywords='Python')
        
        self.assertIn('error', results)
        self.assertIn('API request failed: 500', results['error'])


class TestCacheManager(unittest.TestCase):
    """Тесты для менеджера кэша"""
    
    def setUp(self):
        """Настройка перед каждым тестом"""
        self.cache = CacheManager()
    
    def test_generate_key(self):
        """Тест генерации ключа кэша"""
        key = self.cache._generate_key("test", user_id=123, keywords="Python")
        self.assertEqual(key, "test:keywords:Python:user_id:123")
    
    def test_set_and_get(self):
        """Тест сохранения и получения данных"""
        test_data = {"test": "data"}
        
        # Сохраняем данные
        success = self.cache.set("test_prefix", test_data, user_id=123)
        self.assertTrue(success)
        
        # Получаем данные
        retrieved = self.cache.get("test_prefix", user_id=123)
        self.assertEqual(retrieved, test_data)
    
    def test_delete(self):
        """Тест удаления данных"""
        test_data = {"test": "data"}
        
        # Сохраняем данные
        self.cache.set("test_prefix", test_data, user_id=123)
        
        # Удаляем данные
        deleted = self.cache.delete("test_prefix", user_id=123)
        self.assertTrue(deleted)
        
        # Проверяем, что данные удалены
        retrieved = self.cache.get("test_prefix", user_id=123)
        self.assertIsNone(retrieved)


class TestUserManager(unittest.TestCase):
    """Тесты для менеджера пользователей"""
    
    def setUp(self):
        """Настройка перед каждым тестом"""
        self.user_mgr = UserManager()
        self.test_user_id = 12345
    
    def test_get_user_profile_new(self):
        """Тест получения профиля нового пользователя"""
        profile = self.user_mgr.get_user_profile(self.test_user_id)
        
        self.assertEqual(profile['user_id'], self.test_user_id)
        self.assertEqual(profile['keywords'], '')
        self.assertEqual(profile['location'], '')
        self.assertIsNone(profile['salary_min'])
        self.assertIsNone(profile['salary_max'])
    
    def test_update_user_profile(self):
        """Тест обновления профиля пользователя"""
        # Обновляем профиль
        success = self.user_mgr.update_user_profile(
            self.test_user_id,
            keywords="Python Developer",
            location="Moscow",
            salary_min=100000
        )
        
        self.assertTrue(success)
        
        # Проверяем обновления
        profile = self.user_mgr.get_user_profile(self.test_user_id)
        self.assertEqual(profile['keywords'], 'Python Developer')
        self.assertEqual(profile['location'], 'Moscow')
        self.assertEqual(profile['salary_min'], 100000)
    
    def test_add_to_favorites(self):
        """Тест добавления в избранное"""
        job_data = {
            'id': 'job123',
            'title': 'Test Job',
            'company': 'Test Company'
        }
        
        # Добавляем в избранное
        success = self.user_mgr.add_to_favorites(self.test_user_id, 'job123', job_data)
        self.assertTrue(success)
        
        # Проверяем избранное
        favorites = self.user_mgr.get_user_favorites(self.test_user_id)
        self.assertEqual(len(favorites), 1)
        self.assertEqual(favorites[0]['job_id'], 'job123')
    
    def test_search_history(self):
        """Тест истории поиска"""
        search_params = {
            'keywords': 'Python',
            'location': 'Moscow'
        }
        
        # Добавляем поиск в историю
        success = self.user_mgr.add_search_to_history(self.test_user_id, search_params)
        self.assertTrue(success)
        
        # Проверяем историю
        history = self.user_mgr.get_user_search_history(self.test_user_id)
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]['params'], search_params)


class TestJobFormatter(unittest.TestCase):
    """Тесты для форматировщика вакансий"""
    
    def setUp(self):
        """Настройка перед каждым тестом"""
        self.sample_job = {
            'title': 'Python Developer',
            'company': 'TechCorp',
            'location': 'Moscow',
            'salary': {
                'min': 100000,
                'max': 150000,
                'currency': '₽'
            },
            'employment_type': 'full-time',
            'experience': 'middle',
            'remote': 'hybrid'
        }
    
    def test_format_job_listing(self):
        """Тест форматирования вакансии для списка"""
        formatted = JobFormatter.format_job_listing(self.sample_job)
        
        self.assertIn('Python Developer', formatted)
        self.assertIn('TechCorp', formatted)
        self.assertIn('Moscow', formatted)
        self.assertIn('100,000 - 150,000 ₽', formatted)
    
    def test_format_filters_summary(self):
        """Тест форматирования сводки фильтров"""
        filters = {
            'keywords': 'Python Developer',
            'location': 'Moscow',
            'salary_min': 100000,
            'salary_max': 150000
        }
        
        summary = JobFormatter.format_filters_summary(filters)
        
        self.assertIn('Python Developer', summary)
        self.assertIn('Moscow', summary)
        self.assertIn('100,000 - 150,000 ₽', summary)
    
    def test_clean_text(self):
        """Тест очистки HTML-текста"""
        html_text = "<p>This is <strong>HTML</strong> text</p>"
        cleaned = JobFormatter.clean_text(html_text)
        
        self.assertEqual(cleaned, "This is HTML text")
        self.assertNotIn('<p>', cleaned)
        self.assertNotIn('<strong>', cleaned)
    
    def test_format_search_results(self):
        """Тест форматирования результатов поиска"""
        jobs = [self.sample_job, self.sample_job]
        formatted = JobFormatter.format_search_results(jobs, 1, 2)
        
        self.assertIn('Найдено вакансий: 2', formatted)
        self.assertIn('Страница: 1/2', formatted)
        self.assertIn('Python Developer', formatted)


class TestIntegration(unittest.TestCase):
    """Интеграционные тесты"""
    
    def setUp(self):
        """Настройка перед каждым тестом"""
        self.user_mgr = UserManager()
        self.cache = CacheManager()
        self.formatter = JobFormatter()
        self.test_user_id = 99999
    
    def test_full_workflow(self):
        """Тест полного рабочего процесса"""
        # 1. Создаем профиль пользователя
        profile = self.user_mgr.get_user_profile(self.test_user_id)
        self.assertIsNotNone(profile)
        
        # 2. Обновляем профиль
        success = self.user_mgr.update_user_profile(
            self.test_user_id,
            keywords="Python Developer",
            location="Moscow",
            salary_min=100000
        )
        self.assertTrue(success)
        
        # 3. Добавляем поиск в историю
        search_params = {
            'keywords': 'Python Developer',
            'location': 'Moscow',
            'salary_min': 100000
        }
        history_success = self.user_mgr.add_search_to_history(self.test_user_id, search_params)
        self.assertTrue(history_success)
        
        # 4. Проверяем, что все данные сохранились
        updated_profile = self.user_mgr.get_user_profile(self.test_user_id)
        self.assertEqual(updated_profile['keywords'], 'Python Developer')
        
        history = self.user_mgr.get_user_search_history(self.test_user_id)
        self.assertEqual(len(history), 1)
        
        # 5. Очищаем данные
        clear_success = self.user_mgr.clear_user_data(self.test_user_id)
        self.assertTrue(clear_success)


def run_tests():
    """Запуск всех тестов"""
    # Создаем тестовый набор
    test_suite = unittest.TestSuite()
    
    # Добавляем тесты
    test_suite.addTest(unittest.makeSuite(TestJoobleAPI))
    test_suite.addTest(unittest.makeSuite(TestCacheManager))
    test_suite.addTest(unittest.makeSuite(TestUserManager))
    test_suite.addTest(unittest.makeSuite(TestJobFormatter))
    test_suite.addTest(unittest.makeSuite(TestIntegration))
    
    # Запускаем тесты
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Возвращаем результат
    return result.wasSuccessful()


if __name__ == '__main__':
    print("🧪 Запуск тестов JobSearch Bot...")
    print("=" * 50)
    
    success = run_tests()
    
    if success:
        print("\n✅ Все тесты прошли успешно!")
    else:
        print("\n❌ Некоторые тесты не прошли!")
        sys.exit(1) 