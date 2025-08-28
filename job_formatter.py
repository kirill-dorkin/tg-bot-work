from typing import Dict, List, Any
import re


class JobFormatter:
    @staticmethod
    def format_job_listing(job: Dict[str, Any]) -> str:
        """Форматирование вакансии для списка"""
        try:
            title = job.get('title', 'Без названия')
            company = job.get('company', 'Компания не указана')
            location = job.get('location', 'Локация не указана')
            salary = job.get('salary', '')
            employment_type = job.get('employment_type', '')
            experience = job.get('experience', '')
            remote = job.get('remote', False)
            
            # Форматируем зарплату
            salary_text = ""
            if salary:
                if isinstance(salary, dict):
                    min_sal = salary.get('min', '')
                    max_sal = salary.get('max', '')
                    currency = salary.get('currency', '₽')
                    if min_sal and max_sal:
                        salary_text = f"💰 {min_sal:,} - {max_sal:,} {currency}"
                    elif min_sal:
                        salary_text = f"💰 от {min_sal:,} {currency}"
                    elif max_sal:
                        salary_text = f"💰 до {max_sal:,} {currency}"
                else:
                    salary_text = f"💰 {salary}"
            
            # Форматируем тип занятости
            employment_text = ""
            if employment_type:
                employment_map = {
                    'full-time': '👔 Полная занятость',
                    'part-time': '⏰ Частичная занятость',
                    'contract': '📋 Контракт',
                    'temporary': '⏳ Временная работа',
                    'internship': '🎓 Стажировка'
                }
                employment_text = employment_map.get(employment_type, employment_type)
            
            # Форматируем опыт
            experience_text = ""
            if experience:
                experience_map = {
                    'entry': '🆕 Без опыта',
                    'junior': '👶 Junior',
                    'middle': '👨‍💻 Middle',
                    'senior': '👴 Senior',
                    'lead': '👑 Lead',
                    'manager': '👔 Manager'
                }
                experience_text = experience_map.get(experience, experience)
            
            # Форматируем удаленную работу
            remote_text = ""
            if remote:
                if remote == 'remote':
                    remote_text = "🏠 Удаленно"
                elif remote == 'hybrid':
                    remote_text = "🔄 Гибрид"
                elif remote == 'office':
                    remote_text = "🏢 В офисе"
            
            # Собираем текст
            lines = [
                f"🔹 **{title}**",
                f"🏢 {company}",
                f"📍 {location}"
            ]
            
            if salary_text:
                lines.append(salary_text)
            if employment_text:
                lines.append(employment_text)
            if experience_text:
                lines.append(experience_text)
            if remote_text:
                lines.append(remote_text)
            
            return "\n".join(lines)
            
        except Exception as e:
            return f"Ошибка форматирования вакансии: {str(e)}"

    @staticmethod
    def format_job_details(job: Dict[str, Any]) -> str:
        """Детальное форматирование вакансии"""
        try:
            title = job.get('title', 'Без названия')
            company = job.get('company', 'Компания не указана')
            location = job.get('location', 'Локация не указана')
            description = job.get('description', 'Описание не предоставлено')
            requirements = job.get('requirements', [])
            benefits = job.get('benefits', [])
            contact_info = job.get('contact_info', {})
            
            # Форматируем зарплату
            salary_text = ""
            salary = job.get('salary', '')
            if salary:
                if isinstance(salary, dict):
                    min_sal = salary.get('min', '')
                    max_sal = salary.get('max', '')
                    currency = salary.get('currency', '₽')
                    if min_sal and max_sal:
                        salary_text = f"💰 **Зарплата:** {min_sal:,} - {max_sal:,} {currency}"
                    elif min_sal:
                        salary_text = f"💰 **Зарплата:** от {min_sal:,} {currency}"
                    elif max_sal:
                        salary_text = f"💰 **Зарплата:** до {max_sal:,} {currency}"
                else:
                    salary_text = f"💰 **Зарплата:** {salary}"
            
            # Форматируем требования
            requirements_text = ""
            if requirements:
                if isinstance(requirements, list):
                    requirements_text = "\n".join([f"• {req}" for req in requirements])
                else:
                    requirements_text = str(requirements)
            
            # Форматируем преимущества
            benefits_text = ""
            if benefits:
                if isinstance(benefits, list):
                    benefits_text = "\n".join([f"✅ {benefit}" for benefit in benefits])
                else:
                    benefits_text = str(benefits)
            
            # Форматируем контактную информацию
            contact_text = ""
            if contact_info:
                if isinstance(contact_info, dict):
                    contact_lines = []
                    if contact_info.get('email'):
                        contact_lines.append(f"📧 {contact_info['email']}")
                    if contact_info.get('phone'):
                        contact_lines.append(f"📞 {contact_info['phone']}")
                    if contact_info.get('website'):
                        contact_lines.append(f"🌐 {contact_info['website']}")
                    contact_text = "\n".join(contact_lines)
                else:
                    contact_text = str(contact_info)
            
            # Собираем детальный текст
            lines = [
                f"🔹 **{title}**",
                f"🏢 **Компания:** {company}",
                f"📍 **Локация:** {location}"
            ]
            
            if salary_text:
                lines.append(salary_text)
            
            if requirements_text:
                lines.append(f"\n📋 **Требования:**\n{requirements_text}")
            
            if benefits_text:
                lines.append(f"\n✅ **Преимущества:**\n{benefits_text}")
            
            if contact_text:
                lines.append(f"\n📞 **Контакты:**\n{contact_text}")
            
            # Добавляем описание
            if description:
                # Ограничиваем длину описания
                if len(description) > 500:
                    description = description[:500] + "..."
                lines.append(f"\n📝 **Описание:**\n{description}")
            
            return "\n".join(lines)
            
        except Exception as e:
            return f"Ошибка форматирования деталей вакансии: {str(e)}"

    @staticmethod
    def format_search_results(jobs: List[Dict[str, Any]], page: int = 1, total_pages: int = 1) -> str:
        """Форматирование результатов поиска"""
        if not jobs:
            return "🔍 По вашему запросу ничего не найдено.\n\nПопробуйте изменить параметры поиска."
        
        header = f"🔍 **Найдено вакансий:** {len(jobs)}\n📄 **Страница:** {page}/{total_pages}\n\n"
        
        job_listings = []
        for i, job in enumerate(jobs, 1):
            job_text = f"**{i}.** {JobFormatter.format_job_listing(job)}"
            job_listings.append(job_text)
        
        return header + "\n\n".join(job_listings)

    @staticmethod
    def format_filters_summary(filters: Dict[str, Any]) -> str:
        """Форматирование сводки фильтров"""
        lines = ["🔍 **Текущие фильтры поиска:**"]
        
        if filters.get('keywords'):
            lines.append(f"🔑 **Ключевые слова:** {filters['keywords']}")
        
        if filters.get('location'):
            lines.append(f"📍 **Локация:** {filters['location']}")
        
        if filters.get('salary_min') or filters.get('salary_max'):
            salary_text = "💰 **Зарплата:** "
            if filters.get('salary_min') and filters.get('salary_max'):
                salary_text += f"{filters['salary_min']:,} - {filters['salary_max']:,} ₽"
            elif filters.get('salary_min'):
                salary_text += f"от {filters['salary_min']:,} ₽"
            elif filters.get('salary_max'):
                salary_text += f"до {filters['salary_max']:,} ₽"
            lines.append(salary_text)
        
        if filters.get('experience'):
            lines.append(f"📈 **Опыт:** {filters['experience']}")
        
        if filters.get('employment_type'):
            lines.append(f"🏢 **Тип занятости:** {filters['employment_type']}")
        
        if filters.get('remote') is not None:
            remote_map = {
                'remote': 'Только удаленно',
                'office': 'Только в офисе',
                'hybrid': 'Гибрид',
                'any': 'Не важно'
            }
            remote_text = remote_map.get(filters['remote'], str(filters['remote']))
            lines.append(f"🏠 **Удаленная работа:** {remote_text}")
        
        if len(lines) == 1:
            lines.append("Фильтры не установлены")
        
        return "\n".join(lines)

    @staticmethod
    def clean_text(text: str) -> str:
        """Очистка текста от HTML-тегов и лишних символов"""
        if not text:
            return ""
        
        # Убираем HTML-теги
        text = re.sub(r'<[^>]+>', '', text)
        
        # Убираем лишние пробелы и переносы строк
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        
        return text
 