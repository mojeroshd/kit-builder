#!/usr/bin/env python3
"""Packet CSVs are LF-only (v2.10 lab F-PROC-3; re-shaped
by v2.11 K1 / item 40a, CE-B9-1).

Python's csv module terminates rows with CRLF by default.
A CSV that becomes hash-bound packet content and is then
committed under git's LF normalization changes bytes, and
the binding breaks (the lab's packet CSVs).

The v2.10 guard pattern-matched writer SPELLINGS in
source text and demanded the literal text
`lineterminator` on the same line. It could not see a
writer spelled `writer(f)`, a writer reached through
getattr, or a forbidden terminator held in a variable
(`lt = '\\r\\n'`) — item 40a's value-blindness finding.
The K1 removal is at the value level instead:

- direct csv usage is DELETED from the first-party tree;
  all CSV output goes through the ONE helper,
  TOOLCHAIN/SYSTEM/scripts/python/csv_io.py
  (`write_csv`, which enforces newline='' and
  lineterminator='\\n'), and all CSV input through its
  `dict_reader`;
- this guard bans a raw csv import anywhere else in the
  scan scope (AST-exact: comments and docstrings cannot
  false-positive, aliases cannot slip past);
- and the behavioural tests assert on OUTPUT BYTES
  through the helper — including a variable-indirection
  plant (`lt = '\\r\\n'` fed to a raw writer) that the
  byte assertion must catch, proving the check is on
  values, not spellings.

Vendored trees (research/TOOLS, vendor) and test files
are out of scope — this file itself imports csv for the
indirection plant, as a test file may.
"""
import ast
import csv
import io
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCAN_DIRS = [
    ROOT / "TOOLCHAIN/SYSTEM/scripts/python",
    ROOT / "TOOLCHAIN/FROZEN_FORMAT_V1/tools",
    ROOT / "TOOLCHAIN/FROZEN_FORMAT_V1/src",
    ROOT / "scripts",
]
HELPER = ROOT / "TOOLCHAIN/SYSTEM/scripts/python/csv_io.py"
sys.path.insert(0, str(HELPER.parent))
import csv_io  # noqa: E402


def excluded_path(rel) -> bool:
    """Vendored trees are out of the scan. Item 40b
    (v2.11, K2a): the match runs on the path's POSIX form
    — at v2.10 it matched str(rel), which on Windows
    renders backslashes, so "research/TOOLS" never
    matched and the exclusion silently never fired
    there."""
    posix = rel.as_posix()
    return "research/TOOLS" in posix or "/vendor/" in posix


def _is_test_file(p) -> bool:
    return p.name.startswith("test_") or \
        p.name.endswith("_tests.py") or \
        p.name.endswith("_negative_tests.py")


def csv_ban_violations(dirs, allow=()):
    """[(path, lineno)] for every raw csv import in the
    given directories, outside the vendored exclusion,
    test files, and the `allow` set (the helper itself).
    AST-based: an import is an import however it is
    aliased or formatted."""
    allow = {Path(a).resolve() for a in allow}
    out = []
    for d in dirs:
        d = Path(d)
        if not d.is_dir():
            continue
        for p in sorted(d.rglob("*.py")):
            try:
                rel = p.relative_to(ROOT)
            except ValueError:
                rel = p
            if excluded_path(rel) or _is_test_file(p):
                continue
            if p.resolve() in allow:
                continue
            try:
                tree = ast.parse(p.read_text(
                    encoding="utf-8", errors="replace"))
            except SyntaxError:
                continue
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for a in node.names:
                        if a.name == "csv" or \
                                a.name.startswith("csv."):
                            out.append((str(rel),
                                        node.lineno))
                elif isinstance(node, ast.ImportFrom):
                    if node.module == "csv" or \
                            (node.module or "").startswith(
                                "csv."):
                        out.append((str(rel), node.lineno))
    return out


def assert_lf_only(testcase, data: bytes):
    """The byte-level assertion every CSV output in this
    guard passes through: no CR byte anywhere."""
    testcase.assertNotIn(b"\r", data,
                         f"CRLF/CR bytes in CSV output: "
                         f"{data[:80]!r}")


class CsvBan(unittest.TestCase):
    def test_no_raw_csv_import_outside_the_helper(self):
        bad = csv_ban_violations(SCAN_DIRS, allow={HELPER})
        self.assertEqual(
            bad, [],
            "raw csv imports outside csv_io.py (all CSV "
            f"flows through the one helper): {bad}")

    def test_the_helper_itself_imports_csv(self):
        # The ban's one allowed site must actually be the
        # owner — an emptied helper would pass the ban
        # while every consumer broke.
        tree = ast.parse(HELPER.read_text(encoding="utf-8"))
        mods = [a.name for node in ast.walk(tree)
                if isinstance(node, ast.Import)
                for a in node.names]
        self.assertIn("csv", mods)


class CsvOutputBytes(unittest.TestCase):
    def test_write_csv_stream_emits_lf_only(self):
        buf = io.StringIO()
        csv_io.write_csv(buf, ["a", "b"],
                         [{"a": "1", "b": "2"}])
        assert_lf_only(self, buf.getvalue().encode())
        self.assertEqual(buf.getvalue(), "a,b\n1,2\n")

    def test_write_csv_path_emits_lf_only(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "out.csv"
            csv_io.write_csv(p, ["a", "b"],
                             [{"a": "1", "b": "2"}])
            data = p.read_bytes()
        assert_lf_only(self, data)
        self.assertEqual(data, b"a,b\n1,2\n")

    def test_variable_indirection_plant_is_caught(self):
        # The item-40a plant: the forbidden terminator
        # held in a variable, invisible to any spelling
        # scan. The byte assertion must catch its output.
        lt = "\r\n"
        buf = io.StringIO()
        w = csv.DictWriter(buf, ["a", "b"],
                           lineterminator=lt)
        w.writeheader()
        w.writerow({"a": "1", "b": "2"})
        with self.assertRaises(AssertionError):
            assert_lf_only(self, buf.getvalue().encode())


if __name__ == "__main__":
    unittest.main(verbosity=2)
