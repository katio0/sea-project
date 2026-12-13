"""Преобразование текстового описания в объект моря."""

import re

from sea import Sea, SeaFormatError

IDENTIFIER_PATTERN = r"(?:Sea|море)"
NUMBER_PATTERN = r"[+-]?(?:[0-9]+(?:[.,][0-9]*)?|[.,][0-9]+)(?:[eE][+-]?[0-9]+)?"
PART_PATTERN = r'"[^"\r\n]*"|[^\s"]+'
LINE_PATTERN = rf"\s*(?:{PART_PATTERN})(?:\s+(?:{PART_PATTERN}))*\s*"


class SeaParser:
    """Название в кавычках; первое число — глубина, второе — солёность."""

    def parse(self, text):
        parts = self._split(text)
        names = [part[1:-1].strip() for part in parts if part.startswith('"')]
        numbers = [self._to_number(part) for part in parts
                   if re.fullmatch(NUMBER_PATTERN, part)]
        identifiers = [part for part in parts
                       if re.fullmatch(IDENTIFIER_PATTERN, part, re.IGNORECASE)]
        self._validate_parts(parts, names, numbers, identifiers)
        return Sea(names[0], numbers[0], numbers[1])

    @staticmethod
    def _split(text):
        if not isinstance(text, str) or not re.fullmatch(LINE_PATTERN, text):
            raise SeaFormatError("Нужны части, разделённые пробелами, и парные кавычки")
        return re.findall(PART_PATTERN, text)

    @staticmethod
    def _to_number(text):
        return float(text.replace(",", "."))

    @staticmethod
    def _validate_parts(parts, names, numbers, identifiers):
        if len(names) != 1 or len(numbers) != 2:
            raise SeaFormatError("Укажите одно название в кавычках и два числа")
        if len(identifiers) > 1 or len(parts) != 3 + len(identifiers):
            raise SeaFormatError(
                "Допускается только один необязательный тип Sea или море")
