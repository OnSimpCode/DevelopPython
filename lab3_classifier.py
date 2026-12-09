from collections import Counter
from lab1_setup import clean_review
from lab2_data import DB_FILE, load_reviews


CATEGORIES = {
    "M": "Медицинская",
    "O": "Организационная",
    "C": "Смешанная",
    "#N/A": "Требует проверки"
}


class ComplaintClassifier:
    def classify(self, text):
        text = clean_review(text)
        medical = any(word in text for word in ("лечен", "диагноз", "обследован"))
        organizational = any(word in text for word in ("очеред", "регистратур", "стоимост"))

        if medical and organizational:
            return "C"
        if medical:
            return "M"
        if organizational:
            return "O"
        return "#N/A"


def analyze(reviews):
    classifier = ComplaintClassifier()
    return [(review_id, city, text, classifier.classify(text)) for review_id, city, text in reviews]


if __name__ == "__main__":
    try:
        results = analyze(load_reviews(DB_FILE))
    except FileNotFoundError as error:
        raise SystemExit(str(error))

    for review_id, city, text, category in results:
        print(f"{review_id}. {city} - {category}: {text}")
    counts = Counter(category for _, _, _, category in results)
    print("\nЧисло отзывов по категориям:")
    for category, label in CATEGORIES.items():
        print(f"{category} ({label}): {counts[category]}")
