from typing import Any, Dict, List

import requests

BASE_URL = "https://api.hh.ru"

# Список ID компаний для загрузки
EMPLOYERS_IDS = [
    1455,  # 1C
    1740,  # Яндекс
    3529,  # Сбербанк
    3776,  # МТС
    39305,  # Газпром нефть
    41862,  # X5 Group
    4934,  # ВТБ
    78638,  # Тинькофф
    87021,  # Ozon
    88763,  # Wildberries
    1122462,  # Skillbox
]

# Заголовки для имитации запроса от браузера (чтобы избежать 403)
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}


def get_employer_data(employer_id: int) -> Dict[str, Any]:
    """
    Получает данные о компании по её ID с сайта hh.ru.

    Args:
        employer_id (int): ID компании на hh.ru

    Returns:
        Dict[str, Any]: Словарь с данными о компании

    Raises:
        requests.exceptions.HTTPError: Если запрос к API завершился ошибкой
    """
    url = f"{BASE_URL}/employers/{employer_id}"
    response = requests.get(url, headers=HEADERS)
    response.raise_for_status()
    return response.json()


def get_vacancies_by_employer(
    employer_id: int, per_page: int = 50
) -> List[Dict[str, Any]]:
    """
    Получает список вакансий компании по её ID.

    Args:
        employer_id (int): ID компании на hh.ru
        per_page (int): Количество вакансий на странице (максимум 100)

    Returns:
        List[Dict[str, Any]]: Список словарей с данными о вакансиях
    """
    params = {
        "employer_id": employer_id,
        "per_page": per_page,
        "only_with_salary": True,  # Запрашиваем только вакансии с указанной зарплатой
    }
    url = f"{BASE_URL}/vacancies"
    response = requests.get(url, headers=HEADERS, params=params)
    response.raise_for_status()
    data = response.json()
    return data.get("items", [])


def fetch_all_data() -> Dict[int, List[Dict[str, Any]]]:
    """
    Загружает данные о всех компаниях и их вакансиях.

    Returns:
        Dict[int, List[Dict[str, Any]]]: Словарь, где ключ - ID компании,
                                         значение - список вакансий
    """
    all_data = {}
    for emp_id in EMPLOYERS_IDS:
        try:
            vacancies = get_vacancies_by_employer(emp_id)
            all_data[emp_id] = vacancies
            print(f"Загружено {len(vacancies)} вакансий для компании {emp_id}")
        except Exception as e:
            print(f"Ошибка при загрузке компании {emp_id}: {e}")
            all_data[emp_id] = []
    return all_data
