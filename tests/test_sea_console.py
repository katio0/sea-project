from contextlib import redirect_stdout
from io import StringIO
import unittest
from unittest.mock import patch

from sea import Sea, SeaError
from sea_console import SeaConsole


class SeaConsoleTests(unittest.TestCase):
    def setUp(self):
        self.console = SeaConsole()
        self.output = StringIO()

    def test_empty_table(self):
        with redirect_stdout(self.output):
            self.console.show_table([])
        self.assertIn("Моря не найдены.", self.output.getvalue())

    def test_nonempty_table(self):
        with redirect_stdout(self.output):
            self.console.show_table([Sea("Черное море", 2210.5, 18.2)])
        for text in ("Количество морей: 1", "Название моря", "Глубина, м",
                     "Солёность, ‰", "Черное море", "2210.5", "18.2"):
            with self.subTest(text=text):
                self.assertIn(text, self.output.getvalue())

    def test_long_name_does_not_break_column_alignment(self):
        with redirect_stdout(self.output):
            self.console.show_table([Sea("Очень длинное название моря", 1, 2)])
        rows = [line for line in self.output.getvalue().splitlines() if "|" in line]
        self.assertEqual(rows[0].index("|"), rows[1].index("|"))

    def test_choice_trims_spaces(self):
        with patch("builtins.input", return_value=" 2 "):
            self.assertEqual(self.console.read_choice(), "2")

    def test_salinity_accepts_decimal_comma(self):
        with patch("builtins.input", return_value=" 18,2 "):
            self.assertEqual(self.console.read_salinity("Солёность: "), 18.2)

    def test_salinity_rejects_text(self):
        with patch("builtins.input", return_value="много"), self.assertRaises(SeaError):
            self.console.read_salinity("Солёность: ")

    def test_menu(self):
        with redirect_stdout(self.output):
            self.console.show_menu()
        for text in ("Меню программы", "1.", "2.", "3.", "0."):
            self.assertIn(text, self.output.getvalue())

    def test_errors(self):
        with redirect_stdout(self.output):
            self.console.show_errors(["Первое", "Второе"])
        self.assertEqual(self.output.getvalue(), "Ошибка: Первое\nОшибка: Второе\n")
