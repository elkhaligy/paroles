import colorsys
import unittest

from paroles.domain.color_palette import DEFAULT_PALETTE, Color, choose_palette

RED, GREEN, BLUE = Color(1, 0, 0), Color(0, 1, 0), Color(0, 0, 1)
WHITE, GREY = Color(1, 1, 1), Color(0.5, 0.5, 0.5)


def hue(color):
    return colorsys.rgb_to_hls(color.red, color.green, color.blue)[0]


def lightness(color):
    return colorsys.rgb_to_hls(color.red, color.green, color.blue)[1]


def saturation(color):
    return colorsys.rgb_to_hls(color.red, color.green, color.blue)[2]


class ChoosePaletteTests(unittest.TestCase):
    def test_strongest_hue_leads(self):
        palette = choose_palette([BLUE] * 6 + [GREEN] * 3 + [RED])
        self.assertAlmostEqual(hue(palette.deep), hue(BLUE), delta=0.05)
        self.assertAlmostEqual(hue(palette.contrast), hue(GREEN), delta=0.05)
        self.assertAlmostEqual(hue(palette.accent), hue(RED), delta=0.05)

    def test_large_grey_areas_do_not_hide_the_colour(self):
        palette = choose_palette([WHITE] * 80 + [BLUE] * 20)
        self.assertAlmostEqual(hue(palette.deep), hue(BLUE), delta=0.05)

    def test_background_is_dark_for_every_cover(self):
        for colors in ([WHITE], [RED], [Color(1, 1, 0)], [BLUE, GREEN]):
            with self.subTest(colors=colors):
                self.assertLess(lightness(choose_palette(colors).background), 0.15)

    def test_black_and_white_cover_stays_nearly_grey(self):
        self.assertLess(saturation(choose_palette([WHITE, GREY]).bright), 0.2)

    def test_single_hue_cover_still_gives_three_different_hues(self):
        palette = choose_palette([GREEN])
        hues = {round(hue(color), 2)
                for color in (palette.deep, palette.contrast, palette.accent)}
        self.assertEqual(len(hues), 3)

    def test_no_colours_give_the_default(self):
        self.assertEqual(choose_palette([]), DEFAULT_PALETTE)
