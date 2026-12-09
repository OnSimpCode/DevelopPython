from collections import Counter
import tkinter as tk
from tkinter import ttk

from lab2_data import DB_FILE, DEMO_REVIEWS, load_reviews
from lab3_classifier import CATEGORIES, analyze


def draw_city_chart(canvas, results):
    counts = Counter((city, category) for _, city, _, category in results)
    cities = sorted({city for city, _ in counts})
    colors = ("#13796D", "#2B5B9C", "#7046A0", "#8C561D")
    totals = {city: sum(counts[city, category] for category in CATEGORIES) for city in cities}
    scale = max(totals.values(), default=1)
    canvas.config(height=max(162, 46 + 36 * len(cities)))

    for index, ((category, label), color) in enumerate(zip(CATEGORIES.items(), colors)):
        x = 20 + index * 137
        canvas.create_rectangle(x, 15, x + 12, 27, fill=color, outline="")
        legend = label if category == "#N/A" else f"{category}  {label}"
        canvas.create_text(x + 19, 21, text=legend, anchor="w", fill="#334155")
    canvas.create_text(580, 21, text="Всего отзывов", anchor="w", fill="#475569")

    if not cities:
        canvas.create_text(20, 66, text="Нет отзывов для отображения", anchor="w")
    for index, city in enumerate(cities):
        y = 55 + index * 36
        x = 126
        canvas.create_text(20, y + 11, text=city, anchor="w", fill="#1E293B")
        for category, color in zip(CATEGORIES, colors):
            count = counts[city, category]
            if count:
                width = 430 * count / scale
                canvas.create_rectangle(x, y, x + width, y + 22, fill=color, outline="", tags=category)
                if width >= 22:
                    canvas.create_text(x + width / 2, y + 11, text=count, fill="white", tags=category)
                x += width
        canvas.create_text(580, y + 11, text=totals[city], anchor="w", fill="#1E293B")


def build_window(window, results):
    window.title("Анализ жалоб пациентов")
    window.geometry("860x500")
    window.minsize(720, 440)

    filters = ttk.Frame(window, padding=12)
    filters.pack(fill="x")
    ttk.Label(filters, text="Категория жалобы").pack(side="left", padx=(0, 10))
    selected = tk.StringVar(value="Все")
    category_box = ttk.Combobox(
        filters, state="readonly", textvariable=selected, values=("Все", *CATEGORIES)
    )
    category_box.pack(side="left")
    summary = ttk.Label(filters)
    summary.pack(side="right")

    charts = ttk.Notebook(window)
    charts.pack(fill="x", padx=12)
    chart = tk.Canvas(charts, height=162, bg="white", highlightthickness=0)
    city_chart = tk.Canvas(charts, bg="white", highlightthickness=0)
    charts.add(chart, text="По категориям")
    charts.add(city_chart, text="По городам")
    draw_city_chart(city_chart, results)
    table = ttk.Treeview(window, columns=("city", "category", "review"), show="headings")
    for column, heading, width in (
        ("city", "Город", 95),
        ("category", "Метка", 80),
        ("review", "Текст отзыва", 550),
    ):
        table.heading(column, text=heading)
        table.column(column, width=width, stretch=(column == "review"))
    table.pack(fill="both", expand=True, padx=12, pady=12)

    counts = Counter(category for _, _, _, category in results)
    scale = max(counts.values(), default=1)

    def refresh():
        chosen = selected.get()
        table.delete(*table.get_children())
        visible = 0
        for _, city, text, category in results:
            if chosen in ("Все", category):
                table.insert("", "end", values=(city, category, text))
                visible += 1
        summary.config(text=f"Показано отзывов: {visible} из {len(results)}")
        chart.delete("all")
        for index, (category, label) in enumerate(CATEGORIES.items()):
            y = 22 + index * 36
            width = max(3, 380 * counts[category] / scale)
            color = "#13796D" if chosen in ("Все", category) else "#BFD6D3"
            chart.create_text(12, y, text=f"{category}  {label}", anchor="w", tags=category)
            chart.create_rectangle(200, y - 10, 200 + width, y + 10, fill=color, outline="", tags=category)
            chart.create_text(209 + width, y, text=str(counts[category]), anchor="w", tags=category)

    def select_bar(category):
        selected.set("Все" if selected.get() == category else category)
        refresh()

    for category in CATEGORIES:
        chart.tag_bind(category, "<Button-1>", lambda event, code=category: select_bar(code))
        city_chart.tag_bind(category, "<Button-1>", lambda event, code=category: select_bar(code))
    category_box.bind("<<ComboboxSelected>>", lambda event: refresh())
    refresh()
    return selected, table, chart


if __name__ == "__main__":
    reviews = load_reviews(DB_FILE) if DB_FILE.is_file() else DEMO_REVIEWS
    root = tk.Tk()
    build_window(root, analyze(reviews))
    root.mainloop()
