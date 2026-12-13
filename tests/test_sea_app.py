from pathlib import Path
import unittest
from unittest.mock import Mock, patch

from sea import Sea, SeaFileError
from sea_app import SeaApp
from sea_console import SeaConsole
from sea_file_reader import SeaFileReader


class SeaAppTests(unittest.TestCase):
    def setUp(self):
        self.reader = Mock(spec=SeaFileReader)
        self.console = Mock(spec=SeaConsole)
        self.seas = [Sea("Глубокое", 100, 20), Sea("Мелкое", 10, 15)]
        self.reader.read.return_value = (self.seas, [])
        self.app = SeaApp(self.reader, self.console)

    def test_exit(self):
        self.console.read_choice.return_value = "0"
        self.app.run("seas.txt")
        self.reader.read.assert_called_once_with("seas.txt")
        self.console.show_table.assert_not_called()

    def test_show_all_seas(self):
        self.console.read_choice.side_effect = ["1", "0"]
        self.app.run("seas.txt")
        self.console.show_table.assert_called_once_with(self.seas)

    def test_sort_by_depth_without_changing_original_order(self):
        self.console.read_choice.side_effect = ["2", "0"]
        self.app.run("seas.txt")
        displayed = self.console.show_table.call_args.args[0]
        self.assertEqual([sea.depth for sea in displayed], [10, 100])
        self.assertEqual([sea.depth for sea in self.seas], [100, 10])

    def test_invalid_choice_then_valid_action(self):
        self.console.read_choice.side_effect = ["неверно", "1", "0"]
        self.app.run("seas.txt")
        self.console.show_message.assert_called_once_with(
            "Такого пункта нет. Выберите 0, 1, 2 или 3.")
        self.console.show_table.assert_called_once_with(self.seas)

    def test_salinity_filter_from_menu(self):
        self.console.read_choice.side_effect = ["3", "0"]
        self.console.read_salinity.side_effect = [15, 15]
        self.app.run("seas.txt")
        self.console.show_table.assert_called_once_with([self.seas[1]])

    def test_invalid_range_returns_to_menu(self):
        self.console.read_choice.side_effect = ["3", "1", "0"]
        self.console.read_salinity.side_effect = [20, 10]
        self.app.run("seas.txt")
        self.console.show_message.assert_called_once_with(
            "Ошибка: Минимальная солёность не может быть больше максимальной")
        self.console.show_table.assert_called_once_with(self.seas)

    def test_line_errors_are_displayed(self):
        self.reader.read.return_value = ([], ["Строка 2: ошибка"])
        self.console.read_choice.return_value = "0"
        self.app.run("seas.txt")
        self.console.show_errors.assert_called_once_with(["Строка 2: ошибка"])

    def test_file_error_does_not_open_menu(self):
        self.reader.read.side_effect = SeaFileError("Файл не найден")
        self.app.run("missing.txt")
        self.console.show_message.assert_called_once_with("Ошибка: Файл не найден")
        self.console.show_menu.assert_not_called()

    def test_input_interruption(self):
        for error in (EOFError, KeyboardInterrupt):
            with self.subTest(error=error):
                self.console.reset_mock()
                self.console.read_choice.side_effect = error
                self.app.run("seas.txt")
                self.console.show_message.assert_called_once_with(
                    "\nПрограмма завершена.")

    def test_main_uses_file_beside_program(self):
        import main
        with patch.object(main, "SeaApp") as app_class:
            main.main()
        file_path = Path(main.__file__).with_name("seas.txt")
        app_class.return_value.run.assert_called_once_with(file_path)
