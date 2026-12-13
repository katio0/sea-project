from itertools import permutations
import unittest

from sea import SeaError, SeaFormatError
from sea_parser import SeaParser


class SeaParserTests(unittest.TestCase):
    def setUp(self):
        self.parser = SeaParser()

    def test_name_and_optional_identifier_in_different_positions(self):
        for identifier in (None, "Sea", "sea", "море", "МОРЕ"):
            parts = ['"Черное "', "2210.5", "18.2"]
            if identifier is not None:
                parts.append(identifier)
            self._check_positions(parts)

    def _check_positions(self, parts):
        for order in permutations(parts):
            if order.index("2210.5") < order.index("18.2"):
                with self.subTest(order=order):
                    sea = self.parser.parse(" ".join(order))
                    self.assertEqual((sea.name, sea.depth, sea.salinity),
                                     ("Черное", 2210.5, 18.2))

    def test_multiple_spaces_tabs_and_line_ending(self):
        sea = self.parser.parse('  Sea\t "Черное море"   2210.5\t18.2\n')
        self.assertEqual(sea.name, "Черное море")
        self.assertEqual(sea.depth, 2210.5)

    def test_preserves_internal_spaces_and_punctuation(self):
        for name in ("Море  Лаптевых", "Море № 1", "Test's Sea", "Sea-1"):
            with self.subTest(name=name):
                sea = self.parser.parse(f'" {name} " 1 2')
                self.assertEqual(sea.name, name)

    def test_supported_number_notations(self):
        for number in ("18.2", "18,2", "+18.2", "1.82e1", "182E-1"):
            with self.subTest(number=number):
                self.assertEqual(self.parser.parse(f'"Море" 1 {number}').salinity,
                                 18.2)

    def test_fraction_without_leading_or_trailing_digits(self):
        sea = self.parser.parse('"Море" .5 18.')
        self.assertEqual((sea.depth, sea.salinity), (0.5, 18))

    def test_invalid_format(self):
        lines = (None, 123, "", "  ", 'Sea 1 2', '"Море" 1',
                 '"Море" 1 2 3', '"Море" "Другое" 1 2',
                 'Sea море "Море" 1 2', 'Lake "Море" 1 2',
                 '"Море"1 2', '"Море 1 2', 'Море" 1 2',
                 '"Море" 1 2 мусор', '"Море" 1..5 2',
                 '"Море\nЛаптевых" 1 2')
        for line in lines:
            with self.subTest(line=line), self.assertRaises(SeaFormatError):
                self.parser.parse(line)

    def test_invalid_property_values(self):
        for line in ('" " 1 2', '"Море" -1 2', '"Море" 1 -2',
                     '"Море" 1e999 2', '"Море" 1 1e999'):
            with self.subTest(line=line), self.assertRaises(SeaError):
                self.parser.parse(line)

    def test_parser_can_be_reused_after_error(self):
        with self.assertRaises(SeaError):
            self.parser.parse('"Неверное" -1 2')
        self.assertEqual(self.parser.parse('"Верное" 1 2').name, "Верное")
