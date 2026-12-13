"""Управление загрузкой данных и действиями меню."""

from salinity_filter import filter_by_salinity
from sea import SeaError
from sea_console import SeaConsole
from sea_file_reader import SeaFileReader


class SeaApp:
    """Связывает чтение данных с консольным интерфейсом."""

    def __init__(self, reader=None, console=None):
        self.reader = reader if reader is not None else SeaFileReader()
        self.console = console if console is not None else SeaConsole()

    def run(self, file_path):
        try:
            self._start(file_path)
        except SeaError as error:
            self.console.show_message(f"Ошибка: {error}")
        except (EOFError, KeyboardInterrupt):
            self.console.show_message("\nПрограмма завершена.")

    def _start(self, file_path):
        seas, errors = self.reader.read(file_path)
        self.console.show_errors(errors)
        self._run_menu(seas)

    def _run_menu(self, seas):
        while True:
            self.console.show_menu()
            choice = self.console.read_choice()
            if choice == "0":
                return
            self._execute(choice, seas)

    def _execute(self, choice, seas):
        if choice == "1":
            self.console.show_table(seas)
        elif choice == "2":
            self.console.show_table(sorted(seas, key=lambda sea: sea.depth))
        elif choice == "3":
            self._show_filtered_seas(seas)
        else:
            self.console.show_message("Такого пункта нет. Выберите 0, 1, 2 или 3.")

    def _show_filtered_seas(self, seas):
        try:
            minimum = self.console.read_salinity("Минимальная солёность, ‰: ")
            maximum = self.console.read_salinity("Максимальная солёность, ‰: ")
            filtered_seas = filter_by_salinity(seas, minimum, maximum)
        except SeaError as error:
            self.console.show_message(f"Ошибка: {error}")
            return
        self.console.show_table(filtered_seas)
