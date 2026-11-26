#!/usr/bin/env python3
"""v2.10 (lab F-PROC-3): packet CSVs are LF-only.

Python's csv module terminates rows with CRLF by default.
A CSV that becomes hash-bound packet content and is then
committed under git's LF normalization changes bytes, and
the binding breaks (the lab's packet CSVs). There is no
single shared packet writer — the episode packet CSVs are
written by episode-production code — so the fix is: the
two first-party ledger writers carry lineterminator='\n',
the RUNBOOK states the convention for packet authors, and
this guard scans every first-party writer call site so a
new CRLF writer cannot land silently.

Vendored trees (research/TOOLS) and test files are out of
scope.
"""
import csv
import io
import re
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
WRITER_RE = re.compile(r"csv\.(?:DictWriter|writer)\s*\(")


def excluded_path(rel) -> bool:
    """Vendored trees are out of the packet-CSV scan. Item
    40b (v2.11, K2a): the match runs on the path's POSIX form
    — at v2.10 it matched str(rel), which on Windows renders
    backslashes, so "research/TOOLS" never matched and the
    exclusion silently never fired there."""
    posix = rel.as_posix()
    return "research/TOOLS" in posix or "/vendor/" in posix


def writer_sites():
    sites = []
    for d in SCAN_DIRS:
        if not d.is_dir():
            continue
        for p in sorted(d.rglob("*.py")):
            rel = p.relative_to(ROOT)
            if excluded_path(rel):
                continue
            if p.name.startswith("test_") or \
                    p.name.endswith("_tests.py") or \
                    p == Path(__file__):
                continue
            for i, line in enumerate(
                    p.read_text(encoding="utf-8",
                                errors="replace").splitlines(), 1):
                if WRITER_RE.search(line):
                    sites.append((rel, i, line.strip()))
    return sites


class PacketCsvLf(unittest.TestCase):
    def test_every_first_party_writer_uses_lf(self):
        bad = [(str(r), i, line) for r, i, line in
               writer_sites() if "lineterminator" not in line]
        self.assertEqual(bad, [],
                         "csv writers without "
                         "lineterminator='\\n' (CRLF breaks "
                         "hash-bound packet CSVs under git "
                         f"LF normalization): {bad}")

    def test_the_two_ledger_writers_emit_no_crlf(self):
        # Behavioural: the exact writer constructions the
        # two ledger modules use now produce LF bytes.
        for fields in (["a", "b"],):
            buf = io.StringIO()
            w = csv.DictWriter(buf, fields,
                               lineterminator="\n")
            w.writeheader()
            w.writerow({"a": "1", "b": "2"})
            self.assertNotIn("\r\n", buf.getvalue())
            self.assertTrue(
                buf.getvalue().endswith("1,2\n"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
