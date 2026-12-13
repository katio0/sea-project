from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from sea import Sea, SeaFileError
from sea_file_reader import SeaFileReader
from sea_parser import SeaParser


class SeaFileReaderTests(unittest.TestCase):
    def setUp(self):
        self.folder = TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.file_path = Path(self.folder.name) / "seas.txt"
        self.reader = SeaFileReader()

    def test_valid_file(self):
        self.file_path.write_text('"Черное" 2210.5 18.2\n"Азовское" 13.5 11',
                                  encoding="utf-8")
        seas, errors = self.reader.read(self.file_path)
        self.assertEqual([sea.name for sea in seas], ["Черное", "Азовское"])
        self.assertEqual(errors, [])

    def test_invalid_lines_are_reported_without_stopping_reading(self):
        self.file_path.write_text('\n"Первое" 1 2\nневерная строка\n"Второе" 3 4',
                                  encoding="utf-8")
        seas, errors = self.reader.read(self.file_path)
        self.assertEqual([sea.name for sea in seas], ["Первое", "Второе"])
        self.assertEqual(len(errors), 1)
        self.assertIn("Строка 3:", errors[0])

    def test_empty_and_blank_files(self):
        for text in ("", "\n  \n\t\n"):
            with self.subTest(text=text):
                self.file_path.write_text(text, encoding="utf-8")
                self.assertEqual(self.reader.read(self.file_path), ([], []))

    def test_all_lines_invalid(self):
        self.file_path.write_text('неверно\n"Море" -1 2', encoding="utf-8")
        seas, errors = self.reader.read(self.file_path)
        self.assertEqual(seas, [])
        self.assertEqual(len(errors), 2)

    def test_utf8_bom_is_accepted(self):
        self.file_path.write_text('"Море" 1 2', encoding="utf-8-sig")
        seas, errors = self.reader.read(self.file_path)
        self.assertEqual(len(seas), 1)
        self.assertEqual(errors, [])

    def test_missing_file(self):
        with self.assertRaises(SeaFileError) as caught:
            self.reader.read(self.file_path)
        self.assertIsInstance(caught.exception.__cause__, FileNotFoundError)

    def test_permission_error(self):
        with patch("builtins.open", side_effect=PermissionError("Нет доступа")):
            with self.assertRaises(SeaFileError):
                self.reader.read(self.file_path)

    def test_invalid_encoding(self):
        self.file_path.write_bytes(b'\xff\xfe\x80')
        with self.assertRaises(SeaFileError):
            self.reader.read(self.file_path)

    def test_parser_can_be_provided(self):
        parser = Mock(spec=SeaParser)
        parser.parse.return_value = Sea("Море", 1, 2)
        self.file_path.write_text("передать парсеру", encoding="utf-8")
        seas, errors = SeaFileReader(parser).read(self.file_path)
        parser.parse.assert_called_once_with("передать парсеру")
        self.assertEqual(seas[0].name, "Море")
        self.assertEqual(errors, [])

    def test_unexpected_parser_failure_is_not_hidden(self):
        parser = Mock(spec=SeaParser)
        parser.parse.side_effect = RuntimeError("Ошибка реализации")
        self.file_path.write_text("строка", encoding="utf-8")
        with self.assertRaises(RuntimeError):
            SeaFileReader(parser).read(self.file_path)
