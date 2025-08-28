import requests
import json
from typing import Dict, List, Optional
from loguru import logger
from config import JOOBLE_API_KEY, JOOBLE_BASE_URL


class JoobleAPI:
    def __init__(self):
        self.api_key = JOOBLE_API_KEY
        self.base_url = JOOBLE_BASE_URL
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self.api_key}'
        })

    def search_jobs(self, 
                    keywords: str = "",
                    location: str = "",
                    salary_min: Optional[int] = None,
                    salary_max: Optional[int] = None,
                    experience: Optional[str] = None,
                    employment_type: Optional[str] = None,
                    remote: Optional[bool] = None,
                    page: int = 1,
                    limit: int = 10) -> Dict:
        """
        Поиск вакансий через API Jooble
        """
        try:
            payload = {
                "keywords": keywords,
                "location": location,
                "page": page,
                "limit": limit
            }

            # Добавляем фильтры если они указаны
            if salary_min is not None:
                payload["salary_min"] = salary_min
            if salary_max is not None:
                payload["salary_max"] = salary_max
            if experience:
                payload["experience"] = experience
            if employment_type:
                payload["employment_type"] = employment_type
            if remote is not None:
                payload["remote"] = remote

            logger.info(f"Searching jobs with payload: {payload}")
            
            response = self.session.post(
                f"{self.base_url}/jobs/search",
                json=payload
            )
            
            if response.status_code == 200:
                data = response.json()
                logger.info(f"Found {len(data.get('jobs', []))} jobs")
                return data
            else:
                logger.error(f"API request failed: {response.status_code} - {response.text}")
                return {"error": f"API request failed: {response.status_code}"}
                
        except Exception as e:
            logger.error(f"Error in search_jobs: {str(e)}")
            return {"error": f"Request failed: {str(e)}"}

    def get_job_details(self, job_id: str) -> Dict:
        """
        Получение детальной информации о вакансии
        """
        try:
            response = self.session.get(f"{self.base_url}/jobs/{job_id}")
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Failed to get job details: {response.status_code}")
                return {"error": f"Failed to get job details: {response.status_code}"}
                
        except Exception as e:
            logger.error(f"Error in get_job_details: {str(e)}")
            return {"error": f"Request failed: {str(e)}"}

    def get_employment_types(self) -> List[str]:
        """
        Получение доступных типов занятости
        """
        return ["full-time", "part-time", "contract", "temporary", "internship"]

    def get_experience_levels(self) -> List[str]:
        """
        Получение доступных уровней опыта
        """
        return ["entry", "junior", "middle", "senior", "lead", "manager"] 