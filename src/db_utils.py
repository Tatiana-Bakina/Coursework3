import json

import psycopg2
from psycopg2 import OperationalError, sql

from src.config_loader import get_db_config
from src.data_loader import (
    extract_employers_from_vacancies,
    load_vacancies_from_file,
    prepare_vacancy_data,
)


def create_database():
    """Создаёт базу данных, если она не существует."""
    config = get_db_config()
    db_name = config["dbname"]

    # Подключаемся к стандартной БД postgres, чтобы создать новую
    admin_config = config.copy()
    admin_config["dbname"] = "postgres"

    try:
        conn = psycopg2.connect(**admin_config)
        conn.autocommit = True
        cur = conn.cursor()
        cur.execute(sql.SQL("SELECT 1 FROM pg_database WHERE datname = %s"), (db_name,))
        exists = cur.fetchone()
        if not exists:
            cur.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(db_name)))
            print(f"База данных {db_name} успешно создана.")
        else:
            print(f"База данных {db_name} уже существует.")
        cur.close()
        conn.close()
    except OperationalError as e:
        print(f"Ошибка при создании базы данных: {e}")


def get_connection():
    """Возвращает соединение с нашей БД."""
    config = get_db_config()
    return psycopg2.connect(**config)


def create_tables():
    """Создаёт таблицы employers и vacancies."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            # Таблица компаний
            cur.execute("""
                CREATE TABLE IF NOT EXISTS employers (
                    employer_id INTEGER PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    url VARCHAR(255),
                    description TEXT
                );
            """)
            # Таблица вакансий с внешним ключом
            cur.execute("""
                CREATE TABLE IF NOT EXISTS vacancies (
                    vacancy_id INTEGER PRIMARY KEY,
                    employer_id INTEGER REFERENCES employers(employer_id) ON DELETE CASCADE,
                    name VARCHAR(255) NOT NULL,
                    salary_from INTEGER,
                    salary_to INTEGER,
                    currency VARCHAR(10),
                    url VARCHAR(255)
                );
            """)
            print("Таблицы employers и vacancies успешно созданы (или уже существуют).")


def insert_employer_data(employer_id: int, name: str, url: str, description: str = ""):
    """
    Вставляет данные о компании в таблицу employers.

    Args:
        employer_id (int): ID компании
        name (str): Название компании
        url (str): Ссылка на компанию на hh.ru
        description (str): Описание компании (опционально)
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO employers (employer_id, name, url, description)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (employer_id) DO NOTHING;
            """,
                (employer_id, name, url, description),
            )
            conn.commit()


def insert_vacancy_data(
    vacancy_id: int,
    employer_id: int,
    name: str,
    salary_from: int,
    salary_to: int,
    currency: str,
    url: str,
):
    """
    Вставляет данные о вакансии в таблицу vacancies.

    Args:
        vacancy_id (int): ID вакансии
        employer_id (int): ID компании-работодателя
        name (str): Название вакансии
        salary_from (int): Нижняя граница зарплаты
        salary_to (int): Верхняя граница зарплаты
        currency (str): Валюта (RUR, USD и т.д.)
        url (str): Ссылка на вакансию
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO vacancies (vacancy_id, employer_id, name, salary_from, salary_to, currency, url)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (vacancy_id) DO NOTHING;
            """,
                (vacancy_id, employer_id, name, salary_from, salary_to, currency, url),
            )
            conn.commit()


def fill_database():
    """Основная функция для заполнения БД данными из JSON-файла."""
    create_database()
    create_tables()

    # Загружаем данные из файла
    file_path = "hh_vacancies.json"
    try:
        vacancies_data = load_vacancies_from_file(file_path)
        print(f"Загружено {len(vacancies_data)} вакансий из файла")
    except FileNotFoundError:
        print(f"Файл {file_path} не найден! Проверь, что он лежит в папке проекта.")
        return
    except json.JSONDecodeError as e:
        print(f"Ошибка в формате JSON: {e}")
        return

    # Извлекаем компании
    employers = extract_employers_from_vacancies(vacancies_data)
    print(f"Найдено {len(employers)} компаний")

    # Вставляем компании
    for employer in employers:
        insert_employer_data(
            employer_id=employer["employer_id"],
            name=employer["name"],
            url=employer["url"],
            description=employer.get("description", ""),
        )
        print(f"Компания {employer['name']} добавлена")

    # Вставляем вакансии
    count = 0
    for vacancy in vacancies_data:
        prepared = prepare_vacancy_data(vacancy)
        try:
            insert_vacancy_data(
                vacancy_id=prepared["vacancy_id"],
                employer_id=prepared["employer_id"],
                name=prepared["name"],
                salary_from=prepared["salary_from"],
                salary_to=prepared["salary_to"],
                currency=prepared["currency"],
                url=prepared["url"],
            )
            count += 1
        except Exception as e:
            print(f"Ошибка при вставке вакансии {prepared['vacancy_id']}: {e}")

    print(f"Успешно загружено {count} вакансий в БД!")
