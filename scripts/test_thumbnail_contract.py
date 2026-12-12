import importlib.util
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "thumbnail_contract",
    Path(__file__).resolve().parents[1] / "TOOLCHAIN" / "SYSTEM"
    / "scripts" / "python" / "thumbnail_contract.py",
)
tc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tc)


def make_image(path, size=(1280, 720), color="red", fmt="PNG"):
    from PIL import Image
    Image.new("RGB", size, color).save(path, format=fmt)


class ThumbnailContractTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def fill(self, colors=("red",)):
        for i, color in enumerate(colors):
            make_image(self.dir / f"thumb-{i + 1}.png", color=color)

    def test_one_valid_image_passes(self):
        self.fill()
        self.assertEqual(tc.validate_thumbnails(self.dir), [])

    def test_wrong_count_fails(self):
        self.fill(("red", "green"))  # two = wrong count now
        errors = tc.validate_thumbnails(self.dir)
        self.assertTrue(any("exactly 1" in e for e in errors), errors)

    def test_extra_non_image_file_fails(self):
        self.fill()
        (self.dir / "notes.txt").write_text("not an image")
        errors = tc.validate_thumbnails(self.dir)
        self.assertTrue(any("exactly 1" in e for e in errors), errors)
        self.assertTrue(any("not a decodable image" in e
                            for e in errors), errors)

    def test_duplicate_image_fails(self):
        self.fill(("red", "red"))
        errors = tc.validate_thumbnails(self.dir)
        self.assertTrue(any("exactly 1" in e for e in errors),
                        errors)

    def test_small_and_off_ratio_fail(self):
        make_image(self.dir / "a.png", size=(640, 360))
        errors = tc.validate_thumbnails(self.dir)
        self.assertTrue(any("below" in e for e in errors), errors)
        self.assertTrue(any("below" in e for e in errors), errors)
        (self.dir / "a.png").unlink()
        make_image(self.dir / "b.png", size=(1400, 720), color="green")
        errors = tc.validate_thumbnails(self.dir)
        self.assertTrue(any("16:9" in e for e in errors), errors)

    def test_missing_directory_fails(self):
        errors = tc.validate_thumbnails(self.dir / "nope")
        self.assertTrue(any("not a directory" in e for e in errors),
                        errors)


if __name__ == "__main__":
    unittest.main()
