"""Чтение морей из файла без вывода в консоль."""

from sea import SeaError, SeaFileError
from sea_parser import SeaParser


class SeaFileReader:
    """Возвращает моря и сообщения об ошибочных строках отдельно."""

    def __init__(self, parser=None):
        self.parser = parser if parser is not None else SeaParser()

    def read(self, file_path):
        try:
            with open(file_path, "r", encoding="utf-8-sig") as file:
                return self._read_lines(file)
        except (OSError, UnicodeError) as error:
            message = f"Не удалось прочитать файл {file_path}: {error}"
            raise SeaFileError(message) from error

    def _read_lines(self, lines):
        seas, errors = [], []
        for line_number, line in enumerate(lines, start=1):
            if not line.strip():
                continue
            try:
                seas.append(self.parser.parse(line))
            except SeaError as error:
                errors.append(f"Строка {line_number}: {error}. Строка пропущена.")
        return seas, errors
