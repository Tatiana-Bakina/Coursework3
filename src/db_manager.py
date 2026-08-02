from src.db_utils import get_connection
from typing import List, Tuple, Optional


class DBManager:
    """Класс для выполнения запросов к БД PostgreSQL."""

    def __init__(self):
        self.conn = get_connection()

    def get_companies_and_vacancies_count(self) -> List[Tuple[str, int]]:
        """Возвращает список всех компаний и количество вакансий у каждой."""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT e.name, COUNT(v.vacancy_id) AS vacancy_count
                FROM employers e
                LEFT JOIN vacancies v ON e.employer_id = v.employer_id
                GROUP BY e.employer_id
                ORDER BY vacancy_count DESC;
            """)
            return cur.fetchall()

    def get_all_vacancies(
        self,
    ) -> List[Tuple[str, str, Optional[int], Optional[int], Optional[str], str]]:
        """Возвращает список всех вакансий с названием компании, названием вакансии, зарплатой и ссылкой."""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT e.name, v.name, v.salary_from, v.salary_to, v.currency, v.url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.employer_id
                ORDER BY v.name;
            """)
            return cur.fetchall()

    def get_avg_salary(self) -> Optional[float]:
        """Возвращает среднюю зарплату по вакансиям."""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT AVG(COALESCE(salary_from, salary_to)) AS avg_salary
                FROM vacancies
                WHERE salary_from IS NOT NULL OR salary_to IS NOT NULL;
            """)
            return cur.fetchone()[0]

    def get_vacancies_with_higher_salary(
        self,
    ) -> List[Tuple[str, str, Optional[int], Optional[int], Optional[str], str]]:
        """Возвращает список вакансий с зарплатой выше средней."""
        avg = self.get_avg_salary()
        with self.conn.cursor() as cur:
            cur.execute(
                """
                SELECT e.name, v.name, v.salary_from, v.salary_to, v.currency, v.url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.employer_id
                WHERE COALESCE(v.salary_from, v.salary_to) > %s
                ORDER BY COALESCE(v.salary_from, v.salary_to) DESC;
            """,
                (avg,),
            )
            return cur.fetchall()

    def get_vacancies_with_keyword(
        self, keyword: str
    ) -> List[Tuple[str, str, Optional[int], Optional[int], Optional[str], str]]:
        """Возвращает список вакансий, в названии которых содержится ключевое слово."""
        with self.conn.cursor() as cur:
            cur.execute(
                """
                SELECT e.name, v.name, v.salary_from, v.salary_to, v.currency, v.url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.employer_id
                WHERE v.name ILIKE %s
                ORDER BY v.name;
            """,
                (f"%{keyword}%",),
            )
            return cur.fetchall()

    def close(self):
        """Закрывает соединение с БД."""
        self.conn.close()
