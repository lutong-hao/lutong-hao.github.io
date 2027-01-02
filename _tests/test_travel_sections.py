import tempfile
import unittest
from pathlib import Path

from PIL import Image

from scripts.travel import album_data, album_photos, import_photo


class TravelSectionTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def test_sections_leave_city_colours_and_order_unchanged(self):
        for key, colour in [("04", "blue"), ("03", "grey")]:
            Image.new("RGB", (64, 64), colour).save(self.folder / f"{key}.webp")
        city = album_data(self.folder)
        for key, colour in [("01", "red"), ("02", "orange")]:
            Image.new("RGB", (64, 64), colour).save(self.folder / f"{key}.webp")

        album = album_data(self.folder, sections={"Art": ["02", "01"]})
        self.assertEqual([p["id"] for p in album_photos(album)], ["03", "04", "02", "01"])
        self.assertEqual(album["sections"][0]["title"], "Art")
        self.assertTrue(all(p["palette"] for p in album["sections"][0]["photos"]))
        self.assertEqual({key: album[key] for key in city}, city)

    def test_display_order_preserves_colours_and_appends_new_photos(self):
        for key, colour in [("01", "red"), ("02", "blue"), ("03", "grey"), ("04", "green")]:
            Image.new("RGB", (64, 64), colour).save(self.folder / f"{key}.webp")
        original = album_data(self.folder)
        album = album_data(self.folder, order=["03", "01"])
        self.assertEqual([p["id"] for p in album["photos"]], ["03", "01", "02", "04"])
        self.assertEqual(album["palette"], original["palette"])

    def test_web_crop_does_not_change_the_source(self):
        source = self.folder / "original.png"
        image = Image.new("RGB", (100, 200), "red")
        image.paste("blue", (10, 40, 90, 140))
        image.save(source)
        original = source.read_bytes()
        target = self.folder / "view.webp"
        import_photo(source, target, [10, 20, 80, 50])
        self.assertEqual(source.read_bytes(), original)
        with Image.open(target) as result:
            self.assertEqual(result.size, (80, 100))
            self.assertGreater(result.getchannel("B").getextrema()[0], 240)
