import csv
import json
import requests

#Основні параметри програми
BASE_URL = "https://api.worldbank.org/v2"
COUNTRY = "all"
INDICATOR = "SP.DYN.LE00.IN" 
YEAR = "2019"
PER_PAGE = 500
JSON_FILENAME = "life_expectancy_2019.json"
CSV_FILENAME = "life_expectancy_2019.csv"


def fetch_worldbank_data(base_url, country, indicator, year, per_page):
    #Одержання даних через API Світового банку
    url = (
        f"{base_url}/country/{country}/indicator/{indicator}"
        f"?date={year}&format=json&per_page={per_page}"
    )
    try:
        response = requests.get(url, timeout=15)
        # Перевірка HTTP-статусу
        response.raise_for_status()

        data = response.json()

        # Перевірка коректності структури отриманих даних
        # API Світового банку повертає список із 2 елементів: [метадані, список_записів]
        if not isinstance(data, list) or len(data) < 2 or not data[1]:
            raise ValueError(
                "Отримані дані порожні або мають некоректну структуру."
            )

        print("Дані успішно отримано з API Світового банку.")
        return data

    except requests.exceptions.RequestException as e:
        print(f"Помилка виконання HTTP-запиту: {e}")
    except (ValueError, json.JSONDecodeError) as e:
        print(f"Помилка обробки або валідації даних: {e}")

    return None


def save_to_json(data, filename):
    #Збереження одержаних даних у файл формату JSON.
    if not data:
        print("Немає даних для збереження у JSON.")
        return False

    try:
        with open(filename, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)
        print(f"Створено файл: {filename}")
        return True
    except OSError as e:
        print(f"Помилка відкриття або запису JSON-файлу '{filename}': {e}")
        return False


def convert_and_save_to_csv(data, filename):
    #Виділення необхідних полів, перетворення та збереження даних у CSV.
    if not data or len(data) < 2 or not isinstance(data[1], list):
        print("Некоректні дані для перетворення у CSV.")
        return []

    csv_data = []
    for item in data[1]:
        # Перевіряємо наявність значення та необхідних полів
        if isinstance(item, dict) and item.get("value") is not None:
            country_name = item.get("country", {}).get("value", "Невідомо")
            record_year = item.get("date", "")
            life_expectancy = round(
                float(item["value"]), 2
            )  # Округлення до 2 знаків

            csv_data.append([country_name, record_year, life_expectancy])

    if not csv_data:
        print("Не знайдено жодного запису з числовими значеннями для CSV.")
        return []

    try:
        with open(filename, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(
                ["Country", "Year", "Life expectancy at birth, total (years)"]
            )
            writer.writerows(csv_data)
        print(f"Створено файл: {filename}")
        return csv_data
    except OSError as e:
        print(f"Помилка відкриття або запису CSV-файлу '{filename}': {e}")
        return []


def display_results(json_filename, csv_filename, limit=5):
    #Зчитування та виведення вмісту створених файлів на екран.
    print(f"\nВміст JSON-файлу (перші {limit} записів):")
    print("-" * 55)
    try:
        with open(json_filename, "r", encoding="utf-8") as file:
            json_content = json.load(file)
            for item in json_content[1][:limit]:
                print(json.dumps(item, ensure_ascii=False, indent=4))
    except (OSError, json.JSONDecodeError, IndexError) as e:
        print(f"Не вдалося прочитати JSON-файл: {e}")

    print(f"\nВміст CSV-файлу (заголовок та перші {limit} рядків):")
    print("-" * 55)
    try:
        with open(csv_filename, "r", encoding="utf-8") as file:
            reader = csv.reader(file)
            for i, row in enumerate(reader):
                if i > limit:  # 0-й рядок — заголовок, далі limit рядків даних
                    break
                print(", ".join(row))
    except OSError as e:
        print(f"Не вдалося прочитати CSV-файл: {e}")


def main():
    # 1. Одержання даних через API
    raw_data = fetch_worldbank_data(
        BASE_URL, COUNTRY, INDICATOR, YEAR, PER_PAGE
    )

    # 2. Якщо дані успішно отримано — зберігаємо у JSON та конвертуємо у CSV
    if raw_data:
        json_saved = save_to_json(raw_data, JSON_FILENAME)
        csv_rows = convert_and_save_to_csv(raw_data, CSV_FILENAME)

        # 3. Виведення результатів на екран із збережених файлів
        if json_saved and csv_rows:
            display_results(JSON_FILENAME, CSV_FILENAME, limit=5)


if __name__ == "__main__":
    main()