"""Audit-1 O4: files documented as identical AI1/AI2 copies must stay byte-identical."""
import unittest
from pathlib import Path

AI2 = Path(__file__).resolve().parent
AI1 = AI2.parent / "AI1_Research_Agent"
MIRRORS = ["CHANNEL_IDENTITY.md", ("SKILLS/CHANNEL_CONSTRAINTS.md", "SKILLS_REF/CHANNEL_CONSTRAINTS.md"),
           "RED_LINES_CHECKLIST.md", "LIMITS.json",
           ("SKILLS/cinematic-motion/SKILL.md", "SKILLS_REF/cinematic-motion/SKILL.md")]


class MirrorParity(unittest.TestCase):
    def test_mirrors_identical(self):
        if not AI1.is_dir():
            self.skipTest("AI1 package not beside AI2")
        for m in MIRRORS:
            a2, a1 = (m, m) if isinstance(m, str) else m
            p2 = AI2 / a2
            p1 = AI1 / a1
            with self.subTest(file=a2):
                self.assertTrue(p1.exists() and p2.exists(), f"{a2}: one copy missing")
                self.assertEqual(p1.read_bytes(), p2.read_bytes(), f"{a2}: AI1/AI2 copies differ")


if __name__ == "__main__":
    unittest.main()
