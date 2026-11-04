import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class HandoffTest(unittest.TestCase):
    def test_filters_deduplicates_and_caps_channels(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "recommendations.csv"
            with source.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(
                    f,
                    fieldnames=[
                        "video_id",
                        "title",
                        "channel_name",
                        "channel_id",
                        "opportunity_score",
                    ],
                )
                writer.writeheader()
                writer.writerows(
                    [
                        {
                            "video_id": "abcdefghijk",
                            "title": "A",
                            "channel_name": "One",
                            "channel_id": "c1",
                            "opportunity_score": "80",
                        },
                        {
                            "video_id": "lmnopqrstuv",
                            "title": "B",
                            "channel_name": "One",
                            "channel_id": "c1",
                            "opportunity_score": "75",
                        },
                        {
                            "video_id": "12345678901",
                            "title": "C",
                            "channel_name": "Two",
                            "channel_id": "c2",
                            "opportunity_score": "40",
                        },
                    ]
                )
            output = root / "videos.txt"
            script = Path(__file__).with_name("make_audit_input.py")
            result = subprocess.run(
                [
                    sys.executable,
                    str(script),
                    str(source),
                    "--allow-unapproved",
                    "--output",
                    str(output),
                    "--min-opportunity",
                    "60",
                    "--max-per-channel",
                    "1",
                ],
                check=True,
                text=True,
                capture_output=True,
            )
            self.assertIn("selected=1", result.stdout)
            self.assertEqual(output.read_text(), "abcdefghijk\n")
            with output.with_name("videos_review.csv").open(encoding="utf-8", newline="") as f:
                review = list(csv.DictReader(f))
            self.assertEqual(len(review), 3)
            self.assertEqual(
                [row["reason"] for row in review if row["handoff_status"] == "rejected"],
                ["channel_cap_reached", "below_min_opportunity"],
            )

    def test_prior_review_excludes_ids_and_carries_channel_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "recommendations.csv"
            fieldnames = [
                "video_id",
                "title",
                "channel_name",
                "channel_id",
                "opportunity_score",
            ]
            with source.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(
                    [
                        {
                            "video_id": "abcdefghijk",
                            "title": "Already selected",
                            "channel_name": "One",
                            "channel_id": "c1",
                            "opportunity_score": "90",
                        },
                        {
                            "video_id": "lmnopqrstuv",
                            "title": "Same channel",
                            "channel_name": "One",
                            "channel_id": "c1",
                            "opportunity_score": "85",
                        },
                        {
                            "video_id": "12345678901",
                            "title": "New channel",
                            "channel_name": "Two",
                            "channel_id": "c2",
                            "opportunity_score": "80",
                        },
                    ]
                )

            prior = root / "batch_1_review.csv"
            with prior.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(
                    f, fieldnames=fieldnames + ["handoff_status", "reason"]
                )
                writer.writeheader()
                writer.writerow(
                    {
                        "video_id": "abcdefghijk",
                        "title": "Already selected",
                        "channel_name": "One",
                        "channel_id": "c1",
                        "opportunity_score": "90",
                        "handoff_status": "selected",
                        "reason": "",
                    }
                )

            output = root / "batch_2.txt"
            script = Path(__file__).with_name("make_audit_input.py")
            subprocess.run(
                [
                    sys.executable,
                    str(script),
                    str(source),
                    "--allow-unapproved",
                    "--output",
                    str(output),
                    "--max-per-channel",
                    "1",
                    "--prior-review",
                    str(prior),
                ],
                check=True,
                text=True,
                capture_output=True,
            )
            self.assertEqual(output.read_text(), "12345678901\n")
            with output.with_name("batch_2_review.csv").open(
                encoding="utf-8", newline=""
            ) as f:
                review = list(csv.DictReader(f))
            rejected = {
                row["video_id"]: row["reason"]
                for row in review
                if row["handoff_status"] == "rejected"
            }
            self.assertEqual(
                rejected,
                {
                    "abcdefghijk": "already_selected_prior_batch",
                    "lmnopqrstuv": "channel_cap_reached",
                },
            )


if __name__ == "__main__":
    unittest.main()


def _run(rows, extra=(), fields=("video_id", "channel_id", "opportunity_score", "title")):
    tmp = tempfile.mkdtemp()
    root = Path(tmp)
    source = root / "r.csv"
    with source.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(fields) + [k for k in (rows[0] if rows else {}) if k not in fields])
        w.writeheader()
        w.writerows(rows)
    output = root / "videos.txt"
    script = Path(__file__).with_name("make_audit_input.py")
    res = subprocess.run(
        [sys.executable, str(script), str(source), "--allow-unapproved", "--output", str(output), *extra],
        capture_output=True,
        text=True,
    )
    return res, output


class HardeningTest(unittest.TestCase):
    def row(self, vid="abcdefghijk", ch="c1", score="50", title="T", **kw):
        return {"video_id": vid, "channel_id": ch, "opportunity_score": score, "title": title, **kw}

    def test_empty_selection_exits_nonzero_and_writes_nothing(self):
        res, output = _run([self.row(score="1")], ["--min-opportunity", "99"])
        self.assertEqual(res.returncode, 1)
        self.assertFalse(output.exists())

    def test_nan_score_and_missing_channel_are_rejected(self):
        res, output = _run(
            [self.row(score="nan"), self.row(vid="lmnopqrstuv", ch=""), self.row(vid="12345678901")]
        )
        self.assertEqual(res.returncode, 0)
        self.assertEqual(output.read_text().split(), ["12345678901"])
        review = output.with_name("videos_review.csv").read_text()
        self.assertIn("invalid_opportunity_score", review)
        self.assertIn("missing_channel_id", review)

    def test_existing_status_columns_are_not_duplicated_and_formulas_neutralised(self):
        res, output = _run([self.row(title="=HYPERLINK(1)", handoff_status="old", reason="old")])
        self.assertEqual(res.returncode, 0)
        with output.with_name("videos_review.csv").open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        self.assertEqual(reader.fieldnames.count("handoff_status"), 1)
        self.assertEqual(rows[0]["handoff_status"], "selected")
        self.assertTrue(rows[0]["title"].startswith("'="))

    def test_limit_selects_highest_scores_and_leading_space_formula_is_neutralised(self):
        res, output = _run(
            [
                self.row(vid="abcdefghijk", score="10", title="low"),
                self.row(vid="lmnopqrstuv", score="90", title=" =HYPERLINK(1)"),
                self.row(vid="12345678901", score="50", title="mid"),
            ],
            ["--limit", "1"],
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(output.read_text(), "lmnopqrstuv\n")
        with output.with_name("videos_review.csv").open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        selected = next(row for row in rows if row["handoff_status"] == "selected")
        self.assertEqual(selected["title"], "' =HYPERLINK(1)")


if __name__ == "__main__":
    unittest.main()
