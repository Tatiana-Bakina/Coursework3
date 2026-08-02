from decimal import Decimal

import pytest

from src.db_manager import DBManager


@pytest.fixture
def db():
    """Фикстура для создания подключения к БД."""
    db_manager = DBManager()
    yield db_manager
    db_manager.close()


def test_get_companies_and_vacancies_count(db):
    """Тест: список компаний и количество вакансий."""
    result = db.get_companies_and_vacancies_count()
    assert isinstance(result, list)
    if result:
        assert len(result[0]) == 2  # название компании и количество


def test_get_all_vacancies(db):
    """Тест: список всех вакансий."""
    result = db.get_all_vacancies()
    assert isinstance(result, list)
    if result:
        assert (
            len(result[0]) == 6
        )  # компания, вакансия, зарплата_from, зарплата_to, валюта, ссылка


def test_get_avg_salary(db):
    """Тест: средняя зарплата."""
    avg = db.get_avg_salary()
    assert avg is None or isinstance(avg, (int, float, Decimal))


def test_get_vacancies_with_higher_salary(db):
    """Тест: вакансии с зарплатой выше средней."""
    result = db.get_vacancies_with_higher_salary()
    assert isinstance(result, list)
    if result:
        assert len(result[0]) == 6  # те же поля, что и в get_all_vacancies


def test_get_vacancies_with_keyword(db):
    """Тест: поиск по ключевому слову."""
    result = db.get_vacancies_with_keyword("Python")
    assert isinstance(result, list)
