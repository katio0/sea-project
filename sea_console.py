"""Ввод пользователя и вывод таблицы в терминал."""

from sea import SeaError


class SeaConsole:
    """Консольное представление, не читающее файлы и не разбирающее строки."""

    @staticmethod
    def show_menu():
        print("\nМеню программы «Моря»")
        print("1. Показать таблицу морей")
        print("2. Сортировать моря по глубине")
        print("3. Фильтровать моря по солёности")
        print("0. Выход")

    @staticmethod
    def read_choice():
        return input("Выберите пункт меню: ").strip()

    @staticmethod
    def read_salinity(prompt):
        text = input(prompt).strip().replace(",", ".")
        try:
            return float(text)
        except ValueError as error:
            raise SeaError("Введите солёность числом, например 18,2") from error

    @staticmethod
    def show_message(message):
        print(message)

    def show_errors(self, errors):
        for error in errors:
            self.show_message(f"Ошибка: {error}")

    def show_table(self, seas):
        if not seas:
            self.show_message("Моря не найдены.")
            return
        name_width = max(len("Название моря"), *(len(sea.name) for sea in seas))
        self.show_message(f"\nКоличество морей: {len(seas)}")
        self._print_rows(seas, name_width)

    @staticmethod
    def _print_rows(seas, name_width):
        header = (f"{'Название моря':<{name_width}} | "
                  f"{'Глубина, м':>12} | {'Солёность, ‰':>12}")
        print(header)
        print("-" * len(header))
        for sea in seas:
            print(f"{sea.name:<{name_width}} | {sea.depth:>12g} | {sea.salinity:>12g}")
