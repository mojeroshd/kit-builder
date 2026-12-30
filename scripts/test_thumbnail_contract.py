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


class PackagingRulesTests(unittest.TestCase):
    """Phase 2 packaging (STAGE_RULES P4; RULES K24): story-first
    title <= 55 chars without textbook frames (anchor + number or
    contrast, focal bbox >= 40%), <= 3 words of
    thumbnail text sharing < 50% of the title words, and real
    320x180 / 160x90 previews beside the proof."""

    GOOD_TITLE = "Fort Knox Was Never Audited — Until One Day in 1974"
    PROMPT = "YouTube Thumbnail, a vault door, hard light"
    HOOK = {"anchor": "Fort Knox", "focal_bbox": [0.1, 0.1, 0.8, 0.8]}

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.image = self.dir / "thumb.png"
        make_image(self.image)

    def test_title_cap_and_banned_frames(self):
        self.assertEqual(tc.story_title_problems(self.GOOD_TITLE), [])
        long = "Fort Knox " + "x" * 46
        self.assertTrue(any("55-char" in p for p in
                            tc.story_title_problems(long)))
        self.assertEqual([], tc.story_title_problems("y" * 55))
        # Episodes before 38 keep the 60-char cap.
        self.assertEqual([], tc.story_title_problems("y" * 60, 60))
        for bad in ("The Fort Knox Audit Explained",
                    "What Was the Fort Knox Audit?"):
            self.assertTrue(any("banned" in p for p in
                                tc.story_title_problems(bad)), bad)

    def test_thumbnail_text_words_and_overlap(self):
        title = self.GOOD_TITLE
        self.assertEqual(tc.thumbnail_text_problems("", title), [])
        self.assertEqual(
            tc.thumbnail_text_problems("NOBODY CHECKED", title), [])
        self.assertTrue(any("over 3" in p for p in
                            tc.thumbnail_text_problems(
                                "ONE TWO THREE FOUR", title)))
        # 2 of 3 words repeat the title (67%) -> refused;
        # 1 of 3 (33%) passes; 1 of 2 (50%) is refused.
        self.assertTrue(tc.thumbnail_text_problems(
            "FORT KNOX LIED", title))
        self.assertEqual(tc.thumbnail_text_problems(
            "KNOX GOLD GONE", title), [])
        self.assertTrue(tc.thumbnail_text_problems(
            "KNOX GONE", title))

    def test_proof_writes_real_previews_beside_proof(self):
        out_dir = self.dir / "proof"
        proof = tc.build_proof(self.image, self.PROMPT,
                               self.GOOD_TITLE, "NOBODY CHECKED",
                               preview_dir=out_dir, **self.HOOK)
        self.assertNotIn("mobile_preview", proof)
        self.assertEqual(proof["thumbnail_text"], "NOBODY CHECKED")
        from PIL import Image
        for size in ((320, 180), (160, 90)):
            rec = proof["mobile_previews"]["%dx%d" % size]
            path = out_dir / rec["file"]
            with Image.open(path) as img:
                self.assertEqual(img.size, size)
                self.assertEqual(img.format, "PNG")
        self.assertEqual(tc.validate_proof(
            proof, self.image.read_bytes(), preview_dir=out_dir), [])
        # Tampered preview bytes are caught; a size string is
        # not a preview.
        rec = proof["mobile_previews"]["160x90"]
        make_image(out_dir / rec["file"], size=(160, 90),
                   color="blue")
        self.assertTrue(any("sha256" in p for p in tc.validate_proof(
            proof, preview_dir=out_dir)))
        stale = dict(proof, mobile_previews="320x180")
        self.assertTrue(any("mobile_previews" in p
                            for p in tc.validate_proof(stale)))

    def test_proof_refuses_packaging_violations(self):
        with self.assertRaisesRegex(ValueError, "55-char"):
            tc.build_proof(self.image, self.PROMPT,
                           "Fort Knox 1974 " + "T" * 41, **self.HOOK)
        with self.assertRaisesRegex(ValueError, "banned"):
            tc.build_proof(self.image, self.PROMPT,
                           "Fort Knox Explained", **self.HOOK)
        with self.assertRaisesRegex(ValueError, "over 3"):
            tc.build_proof(self.image, self.PROMPT, self.GOOD_TITLE,
                           "ONE TWO THREE FOUR", **self.HOOK)
        with self.assertRaisesRegex(ValueError, "repeats"):
            tc.build_proof(self.image, self.PROMPT, self.GOOD_TITLE,
                           "FORT KNOX", **self.HOOK)
        good = tc.build_proof(self.image, self.PROMPT,
                              self.GOOD_TITLE, **self.HOOK)
        problems = tc.validate_proof(dict(good, title="Y" * 56))
        self.assertTrue(any("55-char" in p for p in problems))
        # Episodes before 38: 60-char cap, no anchor/focal shape.
        legacy = {k: v for k, v in good.items()
                  if k not in ("anchor", "focal_bbox")}
        self.assertEqual(tc.validate_proof(
            dict(legacy, title="Fort Knox " + "y" * 50), ep_num=37), [])
        self.assertTrue(tc.validate_proof(legacy, ep_num=38))

    def test_title_anchor_number_contrast_and_focal(self):
        with self.assertRaisesRegex(ValueError, "anchor"):
            tc.build_proof(self.image, self.PROMPT, self.GOOD_TITLE,
                           anchor="Area 51",
                           focal_bbox=self.HOOK["focal_bbox"])
        with self.assertRaisesRegex(ValueError, "anchor"):
            tc.build_proof(self.image, self.PROMPT, self.GOOD_TITLE,
                           focal_bbox=self.HOOK["focal_bbox"])
        with self.assertRaisesRegex(ValueError, "number"):
            tc.build_proof(self.image, self.PROMPT,
                           "The Fort Knox Gold Story", **self.HOOK)
        self.assertEqual(tc.title_hook_problems(
            "Fort Knox: Gold Nobody Counted", "Fort Knox"), [])
        with self.assertRaisesRegex(ValueError, "40%"):
            tc.build_proof(self.image, self.PROMPT, self.GOOD_TITLE,
                           anchor="Fort Knox",
                           focal_bbox=[0.2, 0.2, 0.7, 0.7])
        with self.assertRaisesRegex(ValueError, "focal_bbox"):
            tc.build_proof(self.image, self.PROMPT, self.GOOD_TITLE,
                           anchor="Fort Knox")
        self.assertEqual(tc.focal_bbox_problems([0, 0, 0.8, 0.5]), [])
        self.assertTrue(tc.focal_bbox_problems([0.5, 0, 0.4, 1]))

    def test_cli_proof_requires_text_and_writes_previews(self):
        out = self.dir / "rec" / "thumbnail-proof.json"
        rc = tc.main(["proof", "--image", str(self.image),
                      "--prompt", self.PROMPT,
                      "--title", self.GOOD_TITLE,
                      "--thumbnail-text", "", "--anchor", "Fort Knox",
                      "--focal-bbox", "0.1,0.1,0.8,0.8",
                      "--out", str(out)])
        self.assertEqual(rc, 0)
        self.assertTrue((out.parent / "thumb-preview-320x180.png")
                        .is_file())
        self.assertTrue((out.parent / "thumb-preview-160x90.png")
                        .is_file())
        rc = tc.main(["proof", "--image", str(self.image),
                      "--prompt", self.PROMPT, "--title", "Z" * 56,
                      "--thumbnail-text", "", "--anchor", "Z",
                      "--focal-bbox", "0.1,0.1,0.8,0.8",
                      "--out", str(out)])
        self.assertEqual(rc, 2)
        # --anchor and --focal-bbox are required.
        with self.assertRaises(SystemExit):
            tc.main(["proof", "--image", str(self.image),
                     "--prompt", self.PROMPT,
                     "--title", self.GOOD_TITLE,
                     "--thumbnail-text", "", "--out", str(out)])


if __name__ == "__main__":
    unittest.main()
