import json
from typing import Any, Dict, List


def load_vacancies_from_file(file_path: str) -> List[Dict[str, Any]]:
    """
    Загружает данные о вакансиях из JSON-файла.

    Args:
        file_path (str): Путь к файлу с данными

    Returns:
        List[Dict[str, Any]]: Список вакансий
    """
    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)
    # В файле данные лежат внутри ключа "items"
    return data.get("items", [])


def extract_employers_from_vacancies(
    vacancies: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """
    Извлекает уникальные данные о компаниях из списка вакансий.

    Args:
        vacancies (List[Dict[str, Any]]): Список вакансий

    Returns:
        List[Dict[str, Any]]: Список уникальных компаний
    """
    employers_dict = {}
    for vacancy in vacancies:
        employer = vacancy.get("employer", {})
        employer_id = employer.get("id")
        if employer_id and employer_id not in employers_dict:
            employers_dict[employer_id] = {
                "employer_id": int(employer_id),  # Преобразуем в число
                "name": employer.get("name", ""),
                "url": employer.get("alternate_url", ""),
                "description": "",  # В файле нет описания компании
            }
    return list(employers_dict.values())


def prepare_vacancy_data(vacancy: Dict[str, Any]) -> Dict[str, Any]:
    """
    Подготавливает данные вакансии для вставки в БД.

    Args:
        vacancy (Dict[str, Any]): Данные вакансии из JSON

    Returns:
        Dict[str, Any]: Подготовленные данные
    """
    salary = vacancy.get("salary") or {}
    return {
        "vacancy_id": int(vacancy.get("id", 0)),
        "employer_id": int(vacancy.get("employer", {}).get("id", 0)),
        "name": vacancy.get("name", ""),
        "salary_from": salary.get("from"),
        "salary_to": salary.get("to"),
        "currency": salary.get("currency"),
        "url": vacancy.get("alternate_url", ""),
    }
