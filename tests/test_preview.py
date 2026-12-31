"""Offline smoke tests using synthetic pixels only."""
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, PngImagePlugin

SKILL_ROOT = Path(__file__).resolve().parents[1] / "skills" / "bottery-studio"
SCRIPT = SKILL_ROOT / "scripts" / "preview.py"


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

    def invoke(self, *inputs, script=SCRIPT, cwd=None):
        return subprocess.run(
            [sys.executable, "-B", str(script), "--out", str(self.out), *map(str, inputs)],
            cwd=cwd or self.root, capture_output=True, text=True,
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

    def test_readonly_skill_called_from_external_workdir_and_basename_error(self):
        with tempfile.TemporaryDirectory() as ro_tmp, tempfile.TemporaryDirectory() as work_tmp:
            ro_skill = Path(ro_tmp) / "bottery-studio"
            shutil.copytree(SKILL_ROOT, ro_skill)
            # Lock down skill directory tree as read-only
            for dirpath, dirnames, filenames in os.walk(ro_skill, topdown=False):
                for fn in filenames:
                    os.chmod(Path(dirpath) / fn, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)
                os.chmod(dirpath, stat.S_IRUSR | stat.S_IXUSR | stat.S_IRGRP | stat.S_IXGRP)

            def restore_perms():
                for dirpath, _, filenames in os.walk(ro_skill):
                    os.chmod(dirpath, 0o755)
                    for fn in filenames:
                        os.chmod(Path(dirpath) / fn, 0o644)
            self.addCleanup(restore_perms)

            work_dir = Path(work_tmp)
            out_file = work_dir / "review.png"
            self.out = out_file
            res = self.invoke(self.source, script=ro_skill / "scripts" / "preview.py", cwd=work_dir)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertTrue(out_file.is_file())

            # Missing file error should report basename without echoing full temp parent path
            missing = work_dir / "missing-sample.png"
            self.out = work_dir / "review2.png"
            err_res = self.invoke(missing, script=ro_skill / "scripts" / "preview.py", cwd=work_dir)
            self.assertNotEqual(err_res.returncode, 0)
            self.assertIn("missing-sample.png", err_res.stderr)
            self.assertNotIn(str(work_dir), err_res.stderr)
