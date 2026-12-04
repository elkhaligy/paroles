import unittest

from paroles.domain.color_palette import Color
from paroles.domain.image_brightness import measure_brightness

BLACK, WHITE = Color(0, 0, 0), Color(1, 1, 1)


class MeasureBrightnessTests(unittest.TestCase):
    def test_black_and_white(self):
        self.assertAlmostEqual(measure_brightness([BLACK]), 0)
        self.assertAlmostEqual(measure_brightness([WHITE]), 1)

    def test_large_bright_area_counts_but_a_small_spot_does_not(self):
        self.assertAlmostEqual(measure_brightness([BLACK] * 6 + [WHITE] * 4), 1)
        self.assertAlmostEqual(measure_brightness([BLACK] * 19 + [WHITE]), 0)

    def test_no_colours(self):
        self.assertEqual(measure_brightness([]), 0)
