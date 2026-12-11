#!/usr/bin/env python3
"""Skills archive hash coverage (verifier item 3).

skills/SHA256SUMS must pin EVERY tracked file under skills/
except the manifest itself (a file cannot hash itself). The
manifest previously covered only 2 of the 19 skill folders
(channel-taste, cold-review), so CI's `sha256sum -c` verified
a fraction of the archive while reading as full coverage.
This suite fails on partial coverage: a tracked skills/** file
missing from the manifest, a manifest entry naming no tracked
file, or a duplicate entry.

Run: python3 -B scripts/test_skills_archive.py
"""
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "skills" / "SHA256SUMS"
MANIFEST_REL = "skills/SHA256SUMS"
LINE = re.compile(r"^([0-9a-f]{64})  (\S.*)$")


def coverage_errors(manifest_text, tracked):
    """Errors for a manifest against the tracked skills/** set."""
    errors = []
    listed = []
    for line in manifest_text.splitlines():
        if not line.strip():
            continue
        m = LINE.match(line)
        if not m:
            errors.append(f"malformed manifest line: {line!r}")
            continue
        listed.append(m.group(2))
    seen = set()
    for path in listed:
        if path in seen:
            errors.append(f"duplicate manifest entry: {path}")
        seen.add(path)
    expected = {p for p in tracked if p != MANIFEST_REL}
    for path in sorted(expected - seen):
        errors.append(f"tracked skills file not pinned: {path}")
    for path in sorted(seen - expected):
        errors.append(f"manifest entry is not a tracked "
                      f"skills file: {path}")
    return errors


def tracked_skills_files():
    out = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "--", "skills"],
        capture_output=True, text=True, check=True)
    return [line for line in out.stdout.splitlines() if line]


class SkillsArchiveCoverage(unittest.TestCase):
    def test_manifest_covers_every_tracked_skills_file(self):
        tracked = tracked_skills_files()
        self.assertGreater(len(tracked), 2)
        self.assertIn(MANIFEST_REL, tracked)
        errors = coverage_errors(
            MANIFEST.read_text(encoding="utf-8"), tracked)
        self.assertEqual([], errors)

    def test_partial_coverage_is_rejected(self):
        # The pre-fix shape: only two folders pinned.
        tracked = ["skills/SHA256SUMS", "skills/README.md",
                   "skills/channel-taste/SKILL.md",
                   "skills/cold-review/SKILL.md",
                   "skills/tdd/SKILL.md"]
        partial = ("0" * 64 + "  skills/channel-taste/SKILL.md\n"
                   + "0" * 64 + "  skills/cold-review/SKILL.md\n")
        errors = coverage_errors(partial, tracked)
        self.assertTrue(any("skills/tdd/SKILL.md" in e
                            for e in errors), errors)
        self.assertTrue(any("skills/README.md" in e
                            for e in errors), errors)

    def test_stale_and_duplicate_entries_are_rejected(self):
        tracked = ["skills/SHA256SUMS", "skills/tdd/SKILL.md"]
        manifest = ("0" * 64 + "  skills/tdd/SKILL.md\n"
                    + "0" * 64 + "  skills/tdd/SKILL.md\n"
                    + "0" * 64 + "  skills/gone/SKILL.md\n")
        errors = coverage_errors(manifest, tracked)
        self.assertTrue(any("duplicate" in e for e in errors),
                        errors)
        self.assertTrue(any("skills/gone/SKILL.md" in e
                            for e in errors), errors)


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]], verbosity=2)
