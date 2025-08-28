"""
Движок рекомендаций на основе лайков/дизлайков пользователей
"""
import logging
import json
import time
from typing import Dict, List, Any, Optional, Tuple
from collections import defaultdict, Counter
from dataclasses import dataclass, field

from cache_manager import CacheManager
from user_manager import UserManager

logger = logging.getLogger(__name__)


@dataclass
class JobInteraction:
    """Взаимодействие пользователя с вакансией"""
    job_id: str
    user_id: int
    action: str  # 'like', 'dislike', 'favorite', 'view', 'apply'
    timestamp: float = field(default_factory=time.time)
    job_data: Dict[str, Any] = field(default_factory=dict)


@dataclass
class UserPreferences:
    """Предпочтения пользователя"""
    user_id: int
    liked_keywords: Counter = field(default_factory=Counter)
    disliked_keywords: Counter = field(default_factory=Counter)
    preferred_companies: Counter = field(default_factory=Counter)
    avoided_companies: Counter = field(default_factory=Counter)
    salary_range: Tuple[Optional[int], Optional[int]] = (None, None)
    preferred_locations: Counter = field(default_factory=Counter)
    interaction_count: int = 0
    last_updated: float = field(default_factory=time.time)


class RecommendationEngine:
    """Движок рекомендаций для вакансий"""
    
    def __init__(self):
        self.cache_manager = CacheManager()
        self.user_manager = UserManager()
        self.interactions: List[JobInteraction] = []
        self.user_preferences: Dict[int, UserPreferences] = {}
        self.job_scores: Dict[str, float] = {}  # Глобальные оценки вакансий
        
        # Загружаем данные из кэша
        self._load_data()
    
    def record_interaction(self, user_id: int, job_id: str, action: str, job_data: Dict[str, Any] = None):
        """Записать взаимодействие пользователя с вакансией"""
        interaction = JobInteraction(
            job_id=job_id,
            user_id=user_id,
            action=action,
            job_data=job_data or {}
        )
        
        self.interactions.append(interaction)
        self._update_user_preferences(interaction)
        self._update_job_scores(job_id, action)
        
        # Сохраняем в кэш
        self._save_data()
        
        logger.info(f"Записано взаимодействие: пользователь {user_id} {action} вакансию {job_id}")
    
    def like_job(self, user_id: int, job_id: str, job_data: Dict[str, Any]):
        """Лайк вакансии"""
        self.record_interaction(user_id, job_id, 'like', job_data)
        return True
    
    def dislike_job(self, user_id: int, job_id: str, job_data: Dict[str, Any]):
        """Дизлайк вакансии"""
        self.record_interaction(user_id, job_id, 'dislike', job_data)
        return True
    
    def view_job(self, user_id: int, job_id: str, job_data: Dict[str, Any]):
        """Просмотр вакансии"""
        self.record_interaction(user_id, job_id, 'view', job_data)
    
    def apply_to_job(self, user_id: int, job_id: str, job_data: Dict[str, Any]):
        """Отклик на вакансию"""
        self.record_interaction(user_id, job_id, 'apply', job_data)
    
    def get_job_recommendations(self, user_id: int, jobs: List[Dict[str, Any]], 
                              limit: int = 10) -> List[Dict[str, Any]]:
        """Получить рекомендации вакансий для пользователя"""
        if not jobs:
            return []
        
        # Получаем предпочтения пользователя
        preferences = self.user_preferences.get(user_id)
        if not preferences or preferences.interaction_count < 3:
            # Недостаточно данных для персонализации, возвращаем по глобальным оценкам
            return self._rank_by_global_scores(jobs)[:limit]
        
        # Вычисляем персонализированные оценки
        scored_jobs = []
        for job in jobs:
            score = self._calculate_job_score(user_id, job, preferences)
            scored_jobs.append((job, score))
        
        # Сортируем по оценке и возвращаем топ
        scored_jobs.sort(key=lambda x: x[1], reverse=True)
        return [job for job, score in scored_jobs[:limit]]
    
    def get_user_insights(self, user_id: int) -> Dict[str, Any]:
        """Получить инсайты о предпочтениях пользователя"""
        preferences = self.user_preferences.get(user_id)
        if not preferences:
            return {'message': 'Недостаточно данных для анализа'}
        
        # Анализируем предпочтения
        top_keywords = preferences.liked_keywords.most_common(5)
        avoided_keywords = preferences.disliked_keywords.most_common(3)
        top_companies = preferences.preferred_companies.most_common(3)
        avoided_companies = preferences.avoided_companies.most_common(3)
        top_locations = preferences.preferred_locations.most_common(3)
        
        insights = {
            'interaction_count': preferences.interaction_count,
            'top_keywords': [kw for kw, count in top_keywords],
            'avoided_keywords': [kw for kw, count in avoided_keywords],
            'preferred_companies': [comp for comp, count in top_companies],
            'avoided_companies': [comp for comp, count in avoided_companies],
            'preferred_locations': [loc for loc, count in top_locations],
            'salary_insights': self._analyze_salary_preferences(user_id)
        }
        
        return insights
    
    def get_trending_jobs(self, limit: int = 10) -> List[str]:
        """Получить трендовые вакансии (с наибольшим количеством лайков)"""
        job_likes = defaultdict(int)
        
        for interaction in self.interactions:
            if interaction.action == 'like':
                job_likes[interaction.job_id] += 1
        
        # Сортируем по количеству лайков
        trending = sorted(job_likes.items(), key=lambda x: x[1], reverse=True)
        return [job_id for job_id, likes in trending[:limit]]
    
    def get_similar_users(self, user_id: int, limit: int = 5) -> List[int]:
        """Найти пользователей с похожими предпочтениями"""
        user_prefs = self.user_preferences.get(user_id)
        if not user_prefs:
            return []
        
        similarities = []
        
        for other_user_id, other_prefs in self.user_preferences.items():
            if other_user_id == user_id:
                continue
            
            similarity = self._calculate_user_similarity(user_prefs, other_prefs)
            similarities.append((other_user_id, similarity))
        
        # Сортируем по схожести
        similarities.sort(key=lambda x: x[1], reverse=True)
        return [user_id for user_id, sim in similarities[:limit]]
    
    def _update_user_preferences(self, interaction: JobInteraction):
        """Обновить предпочтения пользователя на основе взаимодействия"""
        user_id = interaction.user_id
        
        if user_id not in self.user_preferences:
            self.user_preferences[user_id] = UserPreferences(user_id=user_id)
        
        prefs = self.user_preferences[user_id]
        prefs.interaction_count += 1
        prefs.last_updated = time.time()
        
        job_data = interaction.job_data
        action = interaction.action
        
        # Обновляем предпочтения по ключевым словам
        title = job_data.get('title', '').lower()
        description = job_data.get('description', '').lower()
        keywords = self._extract_keywords(title + ' ' + description)
        
        if action == 'like':
            for keyword in keywords:
                prefs.liked_keywords[keyword] += 1
        elif action == 'dislike':
            for keyword in keywords:
                prefs.disliked_keywords[keyword] += 1
        
        # Обновляем предпочтения по компаниям
        company = job_data.get('company', '').strip()
        if company:
            if action == 'like':
                prefs.preferred_companies[company] += 1
            elif action == 'dislike':
                prefs.avoided_companies[company] += 1
        
        # Обновляем предпочтения по локации
        location = job_data.get('location', '').strip()
        if location and action == 'like':
            prefs.preferred_locations[location] += 1
        
        # Обновляем предпочтения по зарплате
        if action == 'like':
            salary = job_data.get('salary')
            if salary:
                self._update_salary_preferences(prefs, salary)
    
    def _update_job_scores(self, job_id: str, action: str):
        """Обновить глобальную оценку вакансии"""
        if job_id not in self.job_scores:
            self.job_scores[job_id] = 0.0
        
        if action == 'like':
            self.job_scores[job_id] += 1.0
        elif action == 'dislike':
            self.job_scores[job_id] -= 0.5
        elif action == 'favorite':
            self.job_scores[job_id] += 1.5
        elif action == 'apply':
            self.job_scores[job_id] += 2.0
        elif action == 'view':
            self.job_scores[job_id] += 0.1
    
    def _calculate_job_score(self, user_id: int, job: Dict[str, Any], 
                           preferences: UserPreferences) -> float:
        """Вычислить персонализированную оценку вакансии"""
        score = 0.0
        
        # Базовая глобальная оценка
        job_id = job.get('id', '')
        global_score = self.job_scores.get(job_id, 0.0)
        score += global_score * 0.3
        
        # Анализ ключевых слов
        title = job.get('title', '').lower()
        description = job.get('description', '').lower()
        keywords = self._extract_keywords(title + ' ' + description)
        
        keyword_score = 0.0
        for keyword in keywords:
            if keyword in preferences.liked_keywords:
                keyword_score += preferences.liked_keywords[keyword] * 2
            if keyword in preferences.disliked_keywords:
                keyword_score -= preferences.disliked_keywords[keyword] * 3
        
        score += keyword_score * 0.4
        
        # Анализ компании
        company = job.get('company', '').strip()
        if company in preferences.preferred_companies:
            score += preferences.preferred_companies[company] * 1.5
        if company in preferences.avoided_companies:
            score -= preferences.avoided_companies[company] * 2.0
        
        # Анализ локации
        location = job.get('location', '').strip()
        if location in preferences.preferred_locations:
            score += preferences.preferred_locations[location] * 1.0
        
        # Анализ зарплаты
        salary_score = self._calculate_salary_score(job, preferences)
        score += salary_score * 0.2
        
        return max(score, 0.0)  # Не даем отрицательные оценки
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Извлечь ключевые слова из текста"""
        import re
        
        # Простое извлечение ключевых слов
        words = re.findall(r'\b\w+\b', text.lower())
        
        # Фильтруем стоп-слова и короткие слова
        stop_words = {
            'и', 'в', 'на', 'с', 'по', 'для', 'от', 'до', 'из', 'к', 'о', 'об',
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'being'
        }
        
        keywords = []
        for word in words:
            if len(word) > 2 and word not in stop_words:
                keywords.append(word)
        
        return keywords
    
    def _update_salary_preferences(self, preferences: UserPreferences, salary_str: str):
        """Обновить предпочтения по зарплате"""
        # Простой парсинг зарплаты из строки
        import re
        
        numbers = re.findall(r'\d+', salary_str.replace(' ', ''))
        if numbers:
            salary = int(numbers[0])
            
            current_min, current_max = preferences.salary_range
            
            # Обновляем диапазон предпочтений
            if current_min is None:
                current_min = salary
            else:
                current_min = min(current_min, salary)
            
            if current_max is None:
                current_max = salary
            else:
                current_max = max(current_max, salary)
            
            preferences.salary_range = (current_min, current_max)
    
    def _calculate_salary_score(self, job: Dict[str, Any], preferences: UserPreferences) -> float:
        """Вычислить оценку по зарплате"""
        salary_str = job.get('salary', '')
        if not salary_str:
            return 0.0
        
        import re
        numbers = re.findall(r'\d+', salary_str.replace(' ', ''))
        if not numbers:
            return 0.0
        
        job_salary = int(numbers[0])
        user_min, user_max = preferences.salary_range
        
        if user_min is None and user_max is None:
            return 0.0
        
        # Оценка близости к предпочтениям пользователя
        if user_min and user_max:
            user_avg = (user_min + user_max) / 2
            diff = abs(job_salary - user_avg)
            max_diff = (user_max - user_min) / 2
            return max(0, 1 - (diff / max_diff)) if max_diff > 0 else 1.0
        elif user_min:
            return 1.0 if job_salary >= user_min else 0.5
        elif user_max:
            return 1.0 if job_salary <= user_max else 0.5
        
        return 0.0
    
    def _analyze_salary_preferences(self, user_id: int) -> Dict[str, Any]:
        """Анализ предпочтений по зарплате"""
        preferences = self.user_preferences.get(user_id)
        if not preferences:
            return {}
        
        user_min, user_max = preferences.salary_range
        
        result = {}
        if user_min and user_max:
            result['preferred_range'] = f"{user_min:,} - {user_max:,} ₽"
            result['average_preference'] = f"{(user_min + user_max) // 2:,} ₽"
        elif user_min:
            result['minimum_preference'] = f"от {user_min:,} ₽"
        elif user_max:
            result['maximum_preference'] = f"до {user_max:,} ₽"
        else:
            result['message'] = 'Недостаточно данных о зарплатных предпочтениях'
        
        return result
    
    def _calculate_user_similarity(self, user1: UserPreferences, user2: UserPreferences) -> float:
        """Вычислить схожесть между двумя пользователями"""
        similarity = 0.0
        
        # Схожесть по лайкнутым ключевым словам
        common_likes = set(user1.liked_keywords.keys()) & set(user2.liked_keywords.keys())
        if common_likes:
            like_similarity = len(common_likes) / (len(user1.liked_keywords) + len(user2.liked_keywords))
            similarity += like_similarity * 0.4
        
        # Схожесть по предпочтительным компаниям
        common_companies = set(user1.preferred_companies.keys()) & set(user2.preferred_companies.keys())
        if common_companies:
            company_similarity = len(common_companies) / (len(user1.preferred_companies) + len(user2.preferred_companies))
            similarity += company_similarity * 0.3
        
        # Схожесть по локациям
        common_locations = set(user1.preferred_locations.keys()) & set(user2.preferred_locations.keys())
        if common_locations:
            location_similarity = len(common_locations) / (len(user1.preferred_locations) + len(user2.preferred_locations))
            similarity += location_similarity * 0.3
        
        return similarity
    
    def _rank_by_global_scores(self, jobs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Ранжировать вакансии по глобальным оценкам"""
        scored_jobs = []
        
        for job in jobs:
            job_id = job.get('id', '')
            score = self.job_scores.get(job_id, 0.0)
            scored_jobs.append((job, score))
        
        scored_jobs.sort(key=lambda x: x[1], reverse=True)
        return [job for job, score in scored_jobs]
    
    def _save_data(self):
        """Сохранить данные в кэш"""
        try:
            # Сохраняем взаимодействия (последние 1000)
            interactions_data = []
            for interaction in self.interactions[-1000:]:
                interactions_data.append({
                    'job_id': interaction.job_id,
                    'user_id': interaction.user_id,
                    'action': interaction.action,
                    'timestamp': interaction.timestamp,
                    'job_data': interaction.job_data
                })
            
            self.cache_manager.set('recommendation_interactions', json.dumps(interactions_data), ttl=86400*7)  # 7 дней
            
            # Сохраняем предпочтения пользователей
            prefs_data = {}
            for user_id, prefs in self.user_preferences.items():
                prefs_data[str(user_id)] = {
                    'liked_keywords': dict(prefs.liked_keywords),
                    'disliked_keywords': dict(prefs.disliked_keywords),
                    'preferred_companies': dict(prefs.preferred_companies),
                    'avoided_companies': dict(prefs.avoided_companies),
                    'salary_range': prefs.salary_range,
                    'preferred_locations': dict(prefs.preferred_locations),
                    'interaction_count': prefs.interaction_count,
                    'last_updated': prefs.last_updated
                }
            
            self.cache_manager.set('user_preferences', json.dumps(prefs_data), ttl=86400*30)  # 30 дней
            
            # Сохраняем оценки вакансий
            self.cache_manager.set('job_scores', json.dumps(self.job_scores), ttl=86400*7)  # 7 дней
            
        except Exception as e:
            logger.error(f"Ошибка сохранения данных рекомендаций: {e}")
    
    def _load_data(self):
        """Загрузить данные из кэша"""
        try:
            # Загружаем взаимодействия
            interactions_data = self.cache_manager.get('recommendation_interactions')
            if interactions_data:
                interactions_list = json.loads(interactions_data)
                for item in interactions_list:
                    interaction = JobInteraction(
                        job_id=item['job_id'],
                        user_id=item['user_id'],
                        action=item['action'],
                        timestamp=item['timestamp'],
                        job_data=item['job_data']
                    )
                    self.interactions.append(interaction)
            
            # Загружаем предпочтения
            prefs_data = self.cache_manager.get('user_preferences')
            if prefs_data:
                prefs_dict = json.loads(prefs_data)
                for user_id_str, prefs_dict_item in prefs_dict.items():
                    user_id = int(user_id_str)
                    prefs = UserPreferences(user_id=user_id)
                    
                    prefs.liked_keywords = Counter(prefs_dict_item['liked_keywords'])
                    prefs.disliked_keywords = Counter(prefs_dict_item['disliked_keywords'])
                    prefs.preferred_companies = Counter(prefs_dict_item['preferred_companies'])
                    prefs.avoided_companies = Counter(prefs_dict_item['avoided_companies'])
                    prefs.salary_range = tuple(prefs_dict_item['salary_range'])
                    prefs.preferred_locations = Counter(prefs_dict_item['preferred_locations'])
                    prefs.interaction_count = prefs_dict_item['interaction_count']
                    prefs.last_updated = prefs_dict_item['last_updated']
                    
                    self.user_preferences[user_id] = prefs
            
            # Загружаем оценки вакансий
            job_scores_data = self.cache_manager.get('job_scores')
            if job_scores_data:
                self.job_scores = json.loads(job_scores_data)
            
            logger.info(f"Загружены данные рекомендаций: {len(self.interactions)} взаимодействий, "
                       f"{len(self.user_preferences)} пользователей, {len(self.job_scores)} оценок вакансий")
                       
        except Exception as e:
            logger.error(f"Ошибка загрузки данных рекомендаций: {e}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Получить статистику системы рекомендаций"""
        total_interactions = len(self.interactions)
        total_users = len(self.user_preferences)
        
        # Статистика по действиям
        action_stats = defaultdict(int)
        for interaction in self.interactions:
            action_stats[interaction.action] += 1
        
        # Топ ключевых слов
        all_liked_keywords = Counter()
        all_disliked_keywords = Counter()
        
        for prefs in self.user_preferences.values():
            all_liked_keywords.update(prefs.liked_keywords)
            all_disliked_keywords.update(prefs.disliked_keywords)
        
        return {
            'total_interactions': total_interactions,
            'total_users': total_users,
            'action_distribution': dict(action_stats),
            'top_liked_keywords': all_liked_keywords.most_common(10),
            'top_disliked_keywords': all_disliked_keywords.most_common(5),
            'total_job_scores': len(self.job_scores),
            'average_user_interactions': total_interactions / total_users if total_users > 0 else 0
        }


# Глобальный экземпляр движка рекомендаций
recommendation_engine = RecommendationEngine()