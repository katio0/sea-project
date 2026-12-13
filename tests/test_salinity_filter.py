import unittest

from salinity_filter import filter_by_salinity
from sea import Sea, SeaError


class SalinityFilterTests(unittest.TestCase):
    def setUp(self):
        self.seas = [Sea("Первое", 1, 11), Sea("Второе", 2, 18.2),
                     Sea("Третье", 3, 40)]

    def test_range_includes_both_limits(self):
        self.assertEqual(filter_by_salinity(self.seas, 11, 18.2), self.seas[:2])

    def test_range_can_select_no_seas(self):
        self.assertEqual(filter_by_salinity(self.seas, 50, 60), [])

    def test_invalid_ranges(self):
        ranges = [(20, 10), (-1, 10), (0, -1), (0, float("inf")),
                  (float("nan"), 10)]
        for minimum, maximum in ranges:
            with self.subTest(minimum=minimum, maximum=maximum):
                with self.assertRaises(SeaError):
                    filter_by_salinity(self.seas, minimum, maximum)
