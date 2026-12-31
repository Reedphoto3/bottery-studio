"""Offline smoke tests using synthetic pixels only."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, PngImagePlugin

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "clay-avatar-studio" / "scripts" / "preview.py"


class SheetTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.out = self.root / "sheet.png"
        self.source = self.root / "test square.png"
        meta = PngImagePlugin.PngInfo()
        meta.add_text("Comment", "dummy metadata")
        Image.new("RGB", (100, 100), "red").save(self.source, pnginfo=meta)

    def invoke(self, *inputs):
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--out", str(self.out), *map(str, inputs)],
            cwd=self.root, capture_output=True, text=True,
        )

    def test_sizes_masks_order_and_privacy(self):
        original = self.source.read_bytes()
        blue = self.root / "test.png"
        Image.new("RGB", (96, 96), "blue").save(blue)
        result = self.invoke(self.source, blue)
        self.assertEqual(result.returncode, 0, result.stderr)
        with Image.open(self.out) as im:
            self.assertEqual(im.size, (840, 224))
            self.assertFalse(im.info)
            for offset in (0, 420):
                for size, mid in ((28, 90), (32, 192), (64, 326)):
                    for x in (mid - size - 6, mid + 6):
                        pixels = [im.getpixel((offset + x + i, 92)) for i in range(size)]
                        self.assertTrue(all(p[0] > 235 for p in pixels))
                        self.assertEqual(im.getpixel((offset + x + size // 2, 180)), (0, 0, 255))
                self.assertEqual(im.getpixel((offset + 263, 67)), (255, 0, 0))
                self.assertEqual(im.getpixel((offset + 339, 67)), im.getpixel((offset, 67)))
        self.assertEqual(self.source.read_bytes(), original)

    def test_transparent_pixels_show_panel(self):
        Image.new("RGBA", (40, 40), (255, 0, 0, 0)).save(self.source)
        self.assertEqual(self.invoke(self.source).returncode, 0)
        with Image.open(self.out) as im:
            self.assertNotEqual(im.getpixel((70, 92)), im.getpixel((490, 92)))
            self.assertEqual(im.getpixel((70, 92)), im.getpixel((0, 92)))

    def test_no_overwrite(self):
        self.out = self.source
        original = self.source.read_bytes()
        self.assertNotEqual(self.invoke(self.source).returncode, 0)
        self.assertEqual(self.source.read_bytes(), original)

    def test_no_silent_crop(self):
        Image.new("RGB", (20, 40)).save(self.source)
        result = self.invoke(self.source)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("square image", result.stderr)
        self.assertFalse(self.out.exists())
