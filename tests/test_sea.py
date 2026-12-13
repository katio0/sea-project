import unittest

from sea import Sea, SeaError


class SeaTests(unittest.TestCase):
    def test_properties_and_name_trimming(self):
        sea = Sea(" Черное ", 2210.5, 18.2)
        self.assertEqual((sea.name, sea.depth, sea.salinity),
                         ("Черное", 2210.5, 18.2))

    def test_zero_values_are_allowed(self):
        sea = Sea("Море", 0, 0.0)
        self.assertEqual((sea.depth, sea.salinity), (0, 0))

    def test_invalid_names(self):
        for name in ("", "   ", None, 123):
            with self.subTest(name=name), self.assertRaises(SeaError):
                Sea(name, 1, 2)

    def test_invalid_depth_and_salinity(self):
        values = (-1, float("inf"), float("-inf"), float("nan"),
                  "18.2", None, True, False)
        for value in values:
            for depth, salinity in ((value, 18.2), (2210.5, value)):
                with self.subTest(depth=depth, salinity=salinity):
                    with self.assertRaises(SeaError):
                        Sea("Море", depth, salinity)

    def test_error_names_the_invalid_field(self):
        with self.assertRaisesRegex(SeaError, "Глубина"):
            Sea("Море", -1, 18.2)
        with self.assertRaisesRegex(SeaError, "Солёность"):
            Sea("Море", 2210.5, -1)

    def test_string_representation(self):
        self.assertEqual(str(Sea("Черное", 2210.5, 18.2)),
                         "Название: Черное\nГлубина: 2210.5 м\nСолёность: 18.2 ‰")
