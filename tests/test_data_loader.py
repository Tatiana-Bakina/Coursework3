import json


from src.data_loader import (
    extract_employers_from_vacancies,
    load_vacancies_from_file,
    prepare_vacancy_data,
)


def test_load_vacancies_from_file(tmp_path):
    """Тест: загрузка данных из JSON-файла."""
    test_data = {"items": [{"id": "1", "name": "Test"}]}
    file_path = tmp_path / "test.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(test_data, f)

    result = load_vacancies_from_file(str(file_path))
    assert len(result) == 1
    assert result[0]["id"] == "1"


def test_extract_employers_from_vacancies():
    """Тест: извлечение компаний из вакансий."""
    vacancies = [
        {
            "employer": {
                "id": "1001",
                "name": "Yandex",
                "alternate_url": "http://yandex.ru",
            }
        },
        {
            "employer": {
                "id": "1001",
                "name": "Yandex",
                "alternate_url": "http://yandex.ru",
            }
        },
        {"employer": {"id": "1002", "name": "Sber", "alternate_url": "http://sber.ru"}},
    ]
    employers = extract_employers_from_vacancies(vacancies)
    assert len(employers) == 2
    assert employers[0]["employer_id"] == 1001
    assert employers[1]["name"] == "Sber"


def test_prepare_vacancy_data():
    """Тест: подготовка данных вакансии."""
    vacancy = {
        "id": "123",
        "name": "Python Developer",
        "employer": {"id": "1001"},
        "salary": {"from": 100000, "to": 200000, "currency": "RUR"},
        "alternate_url": "http://hh.ru/vacancy/123",
    }
    prepared = prepare_vacancy_data(vacancy)
    assert prepared["vacancy_id"] == 123
    assert prepared["name"] == "Python Developer"
    assert prepared["salary_from"] == 100000
    assert prepared["currency"] == "RUR"
