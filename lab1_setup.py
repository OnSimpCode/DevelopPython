import sys

def clean_review(text):
    return " ".join(text.lower().split())


if __name__ == "__main__":
    review = "  Долго   ждал приёма в регистратуре.  "
    print(f"Интерпретатор Python {sys.version.split()[0]}")
    print("Проект: анализ жалоб пациентов")
    print(f"Исходный отзыв: {review!r}")
    print(f"После очистки: {clean_review(review)}")
