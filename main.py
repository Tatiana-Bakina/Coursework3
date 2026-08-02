from src.db_utils import fill_database
from src.db_manager import DBManager


def print_result(result, title=None):
    """Красиво выводит результаты запросов."""
    if title:
        print(f"\n=== {title} ===\n")
    if not result:
        print("Нет данных.\n")
        return
    for row in result:
        print(row)
    print("\n" + "-" * 50)


def main():
    # Заполняем БД при первом запуске (можно закомментировать после первого раза)
    fill_database()

    db = DBManager()

    while True:
        print("\nВыберите действие:")
        print("1. Список компаний и количество вакансий")
        print("2. Все вакансии")
        print("3. Средняя зарплата по вакансиям")
        print("4. Вакансии с зарплатой выше средней")
        print("5. Поиск вакансий по ключевому слову")
        print("0. Выход")

        choice = input("Введите номер: ")

        if choice == "0":
            break
        elif choice == "1":
            result = db.get_companies_and_vacancies_count()
            print_result(result, "Компании и количество вакансий")
        elif choice == "2":
            result = db.get_all_vacancies()
            print_result(result, "Все вакансии")
        elif choice == "3":
            avg = db.get_avg_salary()
            print(f"\n=== Средняя зарплата ===\n\n{avg:.2f}\n")
        elif choice == "4":
            result = db.get_vacancies_with_higher_salary()
            print_result(result, "Вакансии с зарплатой выше средней")
        elif choice == "5":
            keyword = input("Введите ключевое слово для поиска: ")
            result = db.get_vacancies_with_keyword(keyword)
            print_result(result, f"Вакансии с ключевым словом '{keyword}'")
        else:
            print("Неверный ввод, попробуйте снова.")

    db.close()
    print("Работа завершена.")


if __name__ == "__main__":
    main()
