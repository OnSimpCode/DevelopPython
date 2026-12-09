from contextlib import closing
from pathlib import Path
import sqlite3


LOG_FILE = Path("sample_reviews.txt")
DB_FILE = Path("demo_reviews.sqlite3")
DEMO_REVIEWS = [
    (1, "Уфа", "Долго ждал в очереди на приём."),
    (2, "Уфа", "Назначенное лечение не помогло."),
    (3, "Москва", "Очередь в регистратуре, а диагноз потом не подтвердился."),
    (4, "Москва", "Стоимость приёма оказалась выше заявленной."),
    (5, "Уфа", "После обследования диагноз не объяснили."),
    (6, "Уфа", "Остался недоволен визитом."),
]

def load_reviews(database):
    if not database.is_file():
        raise FileNotFoundError("Сначала запустите python lab2_data.py.")
    with closing(sqlite3.connect(database)) as conn:
        return conn.execute(
            "SELECT id, city, text FROM demo_reviews ORDER BY id"
        ).fetchall()


if __name__ == "__main__":
    lines = ["\t".join((str(review_id), city, text)) for review_id, city, text in DEMO_REVIEWS]
    with LOG_FILE.open("w", encoding="utf-8") as file:
        file.write("\n".join(lines) + "\n")

    print("Считывание файла")
    with LOG_FILE.open(encoding="utf-8") as file:
        first_id, first_city, first_review = file.readline().strip().split("\t")
    print(f"Первая строка: №{first_id}, {first_city.upper()}, {first_review}")

    print("Запись в базу, закрываем connection")
    with closing(sqlite3.connect(DB_FILE)) as conn, conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS demo_reviews "
            "(id INTEGER PRIMARY KEY, city TEXT NOT NULL, text TEXT NOT NULL)"
        )
        conn.executemany("INSERT OR IGNORE INTO demo_reviews VALUES (?, ?, ?)", DEMO_REVIEWS)

    print(f"Текстовый файл: {LOG_FILE}")
    print(f"База данных: {DB_FILE}, записей: {len(load_reviews(DB_FILE))}")
