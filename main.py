import re
from pathlib import Path

from salinity_filter import filter_by_salinity
from sea import Sea, SeaError

IDENTIFIER_PATTERN = r"(?:Sea|море)"
NUMBER_PATTERN = r"[+-]?\d+(?:[.,]\d+)?"
PART_PATTERN = r'"[^"\r\n]*"|[^\s"]+'
LINE_PATTERN = rf"\s*(?:{PART_PATTERN})(?:\s+(?:{PART_PATTERN}))*\s*"


def split_parts(text):
    if not re.fullmatch(LINE_PATTERN, text):
        raise SeaError("Проверьте кавычки и пробелы между частями строки")
    return re.findall(PART_PATTERN, text)


def is_identifier(part):
    return re.fullmatch(IDENTIFIER_PATTERN, part, re.IGNORECASE) is not None


def to_number(text):
    return float(text.replace(",", "."))


def parse_sea(text):
    parts = split_parts(text)
    names = [part[1:-1] for part in parts if part.startswith('"')]
    numbers = [part for part in parts if re.fullmatch(NUMBER_PATTERN, part)]
    identifiers = [part for part in parts if is_identifier(part)]
    if len(names) != 1 or len(numbers) != 2:
        raise SeaError("Укажите одно название в кавычках и два числа")
    if len(identifiers) > 1 or len(parts) != 3 + len(identifiers):
        raise SeaError("Лишние данные в строке. Sea или море можно указать один раз")
    return Sea(names[0], to_number(numbers[0]), to_number(numbers[1]))


def parse_lines(lines):
    seas = []
    for number, line in enumerate(lines, start=1):
        if line.strip():
            try:
                seas.append(parse_sea(line))
            except SeaError as error:
                print(f"Ошибка в строке {number}: {error}. Строка пропущена.")
    return seas


def load_seas(file_path):
    with open(file_path, encoding="utf-8-sig") as file:
        return parse_lines(file)


def sort_by_depth(seas):
    return sorted(seas, key=lambda sea: sea.depth)


def print_table(seas):
    if not seas:
        print("Моря не найдены.")
        return
    name_width = max(len("Название моря"), max(len(sea.name) for sea in seas))
    header = (f"{'Название моря':<{name_width}} | "
              f"{'Глубина, м':>12} | {'Солёность, ‰':>12}")
    print(f"\nКоличество морей: {len(seas)}\n{header}\n{'-' * len(header)}")
    for sea in seas:
        print(f"{sea.name:<{name_width}} | {sea.depth:>12g} | {sea.salinity:>12g}")


def read_salinity(prompt):
    text = input(prompt).strip()
    if not re.fullmatch(NUMBER_PATTERN, text):
        raise SeaError("Введите солёность числом, например 18,2")
    return to_number(text)


def show_salinity_filter(seas):
    try:
        minimum = read_salinity("Минимальная солёность, ‰: ")
        maximum = read_salinity("Максимальная солёность, ‰: ")
        print_table(filter_by_salinity(seas, minimum, maximum))
    except SeaError as error:
        print(f"Ошибка: {error}")


def show_menu():
    print("\nМеню программы «Моря»")
    print("1. Показать таблицу морей")
    print("2. Сортировать моря по глубине")
    print("3. Фильтровать моря по солёности")
    print("0. Выход")


def run_action(choice, seas):
    if choice == "1":
        print_table(seas)
    elif choice == "2":
        print_table(sort_by_depth(seas))
    elif choice == "3":
        show_salinity_filter(seas)
    else:
        print("Такого пункта нет. Выберите 0, 1, 2 или 3.")


def run_menu(seas):
    while True:
        show_menu()
        choice = input("Выберите пункт меню: ").strip()
        if choice == "0":
            return
        run_action(choice, seas)


def main():
    file_path = Path(__file__).with_name("seas.txt")
    try:
        run_menu(load_seas(file_path))
    except (OSError, UnicodeError) as error:
        print(f"Не удалось прочитать файл {file_path.name}: {error}")
    except (EOFError, KeyboardInterrupt):
        print("\nПрограмма завершена.")


if __name__ == "__main__":
    main()
