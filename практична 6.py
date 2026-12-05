import csv

INPUT_CSV = "life_expectancy_2019.csv"
OUTPUT_CSV = "search_life_expectancy_2019.csv"

flag = False

# 1. Виведення наявних даних із CSV-файлу
try:
    with open(INPUT_CSV, "r", encoding="utf-8", newline="") as csvfile:
        reader = csv.DictReader(csvfile)
        fieldnames = reader.fieldnames
        print("Country | Year | Life expectancy at birth, total (years)")
        print("-" * 55)
        for row in reader:
            print(
                f"{row['Country']} : {row['Year']} -> {row['Life expectancy at birth, total (years)']}"
            )
except FileNotFoundError:
    print(f"Файл {INPUT_CSV} не знайдено!")
    exit()
except Exception as e:
    print(f"Помилка під час відкриття або читання файлу {INPUT_CSV}: {e}")
    exit()

# 2. Пошук даних за введеними користувачем назвами країн
try:
    user_input = input(
        "\nВведіть назви країн через кому для пошуку (наприклад: Ukraine, Poland, Japan): "
    ).strip()

    while not user_input:
        user_input = input(
            "Ви нічого не ввели. Введіть назви країн через кому: "
        ).strip()

    # Формуємо список шуканих країн у нижньому регістрі без зайвих пробілів
    target_countries = [
        name.strip().lower() for name in user_input.split(",") if name.strip()
    ]

    with open(INPUT_CSV, "r", encoding="utf-8", newline="") as csvfile:
        reader = csv.DictReader(csvfile)
        found_rows = []

        for row in reader:
            country_value = row.get("Country", "").strip()
            # Підтримка точного або часткового збігу назви країни
            if any(
                target in country_value.lower() for target in target_countries
            ):
                found_rows.append(row)

    print("\nРезультати пошуку:")
    print("-" * 55)

    if found_rows:
        try:
            with open(
                OUTPUT_CSV, "w", encoding="utf-8", newline=""
            ) as csvfile2:
                writer = csv.writer(csvfile2)
                # Записуємо заголовок у новий CSV-файл
                writer.writerow(
                    [
                        "Country",
                        "Year",
                        "Life expectancy at birth, total (years)",
                    ]
                )

                for row in found_rows:
                    flag = True
                    print(
                        f"{row['Country']} : {row['Life expectancy at birth, total (years)']}"
                    )
                    writer.writerow([
                        row["Country"],
                        row["Year"],
                        row["Life expectancy at birth, total (years)"],
                    ])

            print(f"\nРезультати успішно збережено у файл {OUTPUT_CSV}.")
        except Exception as e:
            print(
                f"Помилка під час відкриття або запису файлу {OUTPUT_CSV}: {e}"
            )
    else:
        print(
            f"Даних за введеними країнами ({user_input}) у файлі {INPUT_CSV} не знайдено."
        )

except Exception as e:
    print(f"Помилка під час обробки файлу {INPUT_CSV}: {e}")