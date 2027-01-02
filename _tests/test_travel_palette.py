import unittest

from PIL import Image

from scripts.travel import color_sample, palette


def bands():
    image = Image.new("RGB", (64, 64))
    for i, level in enumerate((24, 64, 104, 144, 184)):
        image.paste((level,) * 3, (0, 13 * i, 64, min(64, 13 * (i + 1))))
    return image


class PhotoPaletteTest(unittest.TestCase):
    def test_sample_combines_artwork_regions_and_skips_the_background(self):
        photo = Image.new("RGB", (512, 256), "red")
        photo.paste("blue", (0, 0, 128, 256))
        photo.paste("green", (384, 0, 512, 256))
        photo.paste("white", (40, 100, 88, 156))
        region = {
            "include": [
                [[2, 2], [22, 2], [22, 98], [2, 98]],
                [[78, 2], [98, 2], [98, 98], [78, 98]],
            ],
            "exclude": [[[6, 35], [19, 35], [19, 65], [6, 65]]],
        }
        sample = color_sample(photo, region)
        self.assertEqual(sample.size, (64, 64))
        self.assertEqual({rgb for _, rgb in sample.getcolors()}, {(0, 0, 255), (0, 128, 0)})
        self.assertEqual(sum(s["weight"] for s in palette(sample)), 4096)

    def test_excluding_a_window_keeps_the_surrounding_fresco(self):
        photo = Image.new("RGB", (256, 256), "blue")
        photo.paste("white", (100, 100, 156, 156))
        region = {"exclude": [[[50, 20], [80, 50], [50, 80], [20, 50]]]}
        self.assertEqual(color_sample(photo, region).getcolors(), [(4096, (0, 0, 255))])

    def test_invalid_sample_masks_are_rejected(self):
        photo = Image.new("RGB", (256, 256))
        for mask in ({"include": []}, {"include": [[[0, 0], [0, 1]]]},
                     {"exclude": [[[-1, 0], [0, 0], [1, 1]]]}, {"unknown": []}):
            with self.subTest(mask=mask), self.assertRaises(ValueError):
                color_sample(photo, mask)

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
