import argparse
import csv
from collections import defaultdict
from tabulate import tabulate

def parse_args():
    parser = argparse.ArgumentParser(
        description="Анализ макроэкономических данных: вычисление среднего ВВП по странам"
    )
    parser.add_argument(
        "--files",
        nargs="+",
        required=True,
        help="Пути к CSV-файлам с данными. Можно передать несколько файлов."
    )
    parser.add_argument(
        "--report",
        required=True,
        choices=["average-gdp"],
        help="Название отчета. В текущей версии поддерживается только 'average-gdp'."
    )
    return parser.parse_args()

def read_gdp_by_country(file_paths):
    """
    Возвращает словарь: country -> список значений gdp (float).
    """
    gdp_by_country = defaultdict(list)
    for path in file_paths:
        with open(path, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            # Требуется столбец 'country' и 'gdp'
            for row in reader:
                country = row.get("country")
                gdp_str = row.get("gdp")
                if country is None or gdp_str is None or gdp_str == "":
                    continue  # пропускаем некорректные или неполные строки
                try:
                    gdp = float(gdp_str)
                except ValueError:
                    continue  # пропускаем некорректные значения
                gdp_by_country[country].append(gdp)
    return gdp_by_country

def compute_avg_by_country(gdp_by_country):
    """
    Возвращает список кортежей (country, avg_gdp), отсортированный по avg_gdp убыванию.
    """
    result = []
    for country, values in gdp_by_country.items():
        if values:
            avg = sum(values) / len(values)
            result.append((country, avg))
    # сортировка по убыванию среднего GDP
    result.sort(key=lambda x: x[1], reverse=True)
    return result

def format_gdp_value(val):
    """
    Форматирование значения GDP: если число близко к целому, выводим без десятичных,
    иначе - с двумя знаками после запятой.
    """
    if abs(val - round(val)) < 1e-6:
        return str(int(round(val)))
    else:
        return f"{val:.2f}"

def main():
    args = parse_args()

    # Чтение и агрегация по странам
    file_paths = []
    for p in args.files:
        file_paths.extend(p if isinstance(p, list) else [p])
    # Упрощение: если пользователь передал файлы одним списком внутри, развернём:
    flattened = []
    for item in file_paths:
        if isinstance(item, (list, tuple)):
            flattened.extend(item)
        else:
            flattened.append(item)
    gdp_by_country = read_gdp_by_country(flattened)

    # Формирование отчета
    avg_by_country = compute_avg_by_country(gdp_by_country)

    # Подготовка и вывод таблицы
    table = []
    for country, avg_gdp in avg_by_country:
        table.append([country, format_gdp_value(avg_gdp)])

    if not table:
        print("Нет данных для формирования отчета.")
        return

    # Название отчета в заголовке
    header = f"Отчет: {args.report}"
    print(header)
    print(tabulate(table, headers=["Country", "Average GDP"], tablefmt="github"))

if __name__ == "__main__":
    main()
