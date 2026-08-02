from src.db_utils import (
    create_tables,
    fill_database,
    get_connection,
    insert_employer_data,
    insert_vacancy_data,
)


def test_get_connection():
    """Тест: подключение к БД."""
    conn = get_connection()
    assert conn is not None
    conn.close()


def test_create_tables():
    """Тест: создание таблиц."""
    create_tables()
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
                            """)
            tables = [row[0] for row in cur.fetchall()]
            assert "employers" in tables
            assert "vacancies" in tables


def test_insert_employer_data():
    """Тест: вставка компании."""
    employer_id = 9999
    insert_employer_data(
        employer_id, "Test Company", "https://test.com", "Test description"
    )
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM employers WHERE employer_id = %s", (employer_id,)
            )
            result = cur.fetchone()
            assert result is not None
            assert result[1] == "Test Company"


def test_insert_vacancy_data():
    """Тест: вставка вакансии."""
    vacancy_id = 99999
    insert_vacancy_data(
        vacancy_id,
        9999,
        "Test Vacancy",
        100000,
        200000,
        "RUR",
        "https://test.com/vacancy",
    )
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM vacancies WHERE vacancy_id = %s", (vacancy_id,))
            result = cur.fetchone()
            assert result is not None
            assert result[2] == "Test Vacancy"


def test_fill_database():
    """Тест: заполнение БД."""
    fill_database()  # Проверяем, что выполняется без ошибок
