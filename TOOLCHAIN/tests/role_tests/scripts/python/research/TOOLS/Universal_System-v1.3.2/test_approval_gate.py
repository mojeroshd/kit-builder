import csv
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "Universal_System-v1.3.2/make_audit_input.py"


class ApprovalGateRegression(unittest.TestCase):
    def run_rows(self, rows, flags=(), fields=None, prior=None):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            source = p / "recommendations.csv"
            names = fields or list(dict.fromkeys(k for row in rows for k in row))
            with source.open("w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=names)
                w.writeheader()
                w.writerows(rows)
            args = [sys.executable, str(SCRIPT), str(source), "--output", str(p / "videos.txt"), *flags]
            if prior:
                prior_path = p / "prior.csv"
                with prior_path.open("w", newline="") as f:
                    w = csv.DictWriter(f, fieldnames=list(prior[0]))
                    w.writeheader()
                    w.writerows(prior)
                args += ["--prior-review", str(prior_path)]
            r = subprocess.run(args, text=True, capture_output=True)
            files = {x.name: x.read_text() for x in p.iterdir() if x.name.startswith("videos")}
            return r, files

    def row(self, vid, status, score=80, channel="c1", relevance="relevant"):
        return dict(video_id=vid, channel_id=channel, opportunity_score=score,
                    review_status=status, topic_relevance=relevance)

    def test_nonapproved_cannot_consume_limit_or_channel_cap(self):
        rows = [
            self.row("aaaaaaaaaaa", "rejected", 99, relevance="irrelevant"),
            self.row("bbbbbbbbbbb", "", 98),
            self.row("ccccccccccc", "needs_review", 97),
            self.row("ddddddddddd", "approved", 90),
        ]
        r, files = self.run_rows(rows, ["--limit", "1", "--max-per-channel", "1"])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(files["videos.txt"], "ddddddddddd\n")

    def test_missing_status_column_fails_closed_without_outputs(self):
        r, files = self.run_rows([dict(video_id="aaaaaaaaaaa", channel_id="c1", opportunity_score=90)])
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(files)

    def test_empty_status_rejects_all_without_writes(self):
        r, files = self.run_rows([self.row("aaaaaaaaaaa", "")])
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(files)

    def test_approved_but_contradictory_relevance_is_not_selected(self):
        r, files = self.run_rows([self.row("aaaaaaaaaaa", "approved", relevance="irrelevant")])
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(files)

    def test_normalized_approved_is_accepted(self):
        r, files = self.run_rows([self.row("aaaaaaaaaaa", " Approved ")])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(files["videos.txt"], "aaaaaaaaaaa\n")

    def test_legacy_bypass_requires_explicit_flag_and_warning(self):
        r, files = self.run_rows([dict(video_id="aaaaaaaaaaa", channel_id="c1", opportunity_score=90)],
                                 ["--allow-unapproved"])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("WARNING", r.stderr)
        self.assertEqual(files["videos.txt"], "aaaaaaaaaaa\n")

    def test_unapproved_prior_selected_fails_closed(self):
        prior = [dict(video_id="zzzzzzzzzzz", channel_id="c1",
                      handoff_status="selected", review_status="rejected")]
        r, files = self.run_rows([self.row("aaaaaaaaaaa", "approved")], prior=prior)
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(files)


if __name__ == "__main__":
    unittest.main()