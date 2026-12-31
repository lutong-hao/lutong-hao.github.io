import unittest

from PIL import Image

from scripts.travel import palette


def bands():
    image = Image.new("RGB", (64, 64))
    for i, level in enumerate((24, 64, 104, 144, 184)):
        image.paste((level,) * 3, (0, 13 * i, 64, min(64, 13 * (i + 1))))
    return image


class PhotoPaletteTest(unittest.TestCase):
    def test_red_wraps_around_zero_and_is_counted_once(self):
        image = bands()
        image.paste((210, 25, 45), (0, 0, 32, 2))
        image.paste((210, 25, 21), (32, 0, 64, 2))
        colors = palette(image, with_accent=True)
        self.assertEqual(len(colors), 5)
        self.assertEqual(sum(c["weight"] for c in colors), 4096)
        self.assertEqual([c for c in colors if c.get("accent")],
                         [{"hex": "#d21921", "weight": 128, "accent": True}])
        self.assertFalse(any(c.get("accent") for c in palette(image)))

    def test_no_accent_preserves_the_original_five_colors_and_weights(self):
        for rows in (0, 1, 12):
            with self.subTest(rows=rows):
                image = bands()
                # A flat scene, a few stray pixels, or a large dominant patch.
                image.paste((220, 35, 40), (0, 0, 10 if rows == 1 else 64, rows))
                self.assertEqual(palette(image, with_accent=True), palette(image))

    def test_another_shade_of_the_same_blue_is_not_an_accent(self):
        image = bands()
        image.paste((70, 110, 150), (0, 0, 64, 26))
        image.paste((20, 110, 200), (0, 0, 64, 4))
        self.assertEqual(palette(image, with_accent=True), palette(image))
