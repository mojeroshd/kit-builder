#!/usr/bin/env python3
"""WS2 standing tests (lean-contract migration, 2026-12-10):
the yield-ledger run records and the ledger builder.

Proven here:
  * a FAILING preflight appends a run record (red-team
    finding Y1: before WS2 it wrote none) — the failing
    layer carries the FAIL, the layers never reached are
    named not_run, and the seal record is still NOT written;
  * an INCOMPLETE preflight records INCOMPLETE the same way;
  * the recorder's verdict normalisation (NO_AUDIO ->
    NOT_APPLICABLE, FINDINGS -> FAIL with the raw spelling
    preserved) and its append-only shape;
  * the builder counts exposures and critical-path minutes
    from production runs only, renders missing timing as
    "unknown" (never 0), and counts a catch ONLY when a
    human confirmed it.

Run: python3 -B TOOLCHAIN/FROZEN_FORMAT_V1/tools/yield_ledger_tests.py
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_yield_ledger as byl  # noqa: E402
import still_preflight as sp  # noqa: E402

PREFLIGHT = HERE / "still_preflight.py"


def _args(tmp, **over):
    base = {"shotlist": str(tmp / "shotlist.json"),
            "pool": str(tmp / "pool.json"),
            "cues": str(tmp / "cues.json"),
            "narration": None, "asr_words": None}
    base.update(over)
    return SimpleNamespace(**base)


def _recorder(tmp, **over):
    return sp.RunRecorder(tmp / "preflight-runs.jsonl",
                          "production", _args(tmp, **over))


def _read_log(path):
    return [json.loads(line)
            for line in Path(path).read_text().splitlines()
            if line.strip()]


class RecorderTests(unittest.TestCase):
    def test_failure_inside_a_layer_records_that_layer(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            rec = _recorder(tmp)
            rec.begin("input_gate")
            rec.verdict("input_gate", "PASS")
            rec.begin("word_sync")
            rec.finish(1)
            (row,) = _read_log(tmp / "preflight-runs.jsonl")
            self.assertEqual(row["exit_status"], "FAIL")
            self.assertEqual(row["failed_layer"], "word_sync")
            self.assertEqual(
                row["checks"]["word_sync"]["verdict"], "FAIL")
            self.assertEqual(
                row["checks"]["word_sync"]["catch"],
                "unconfirmed")
            self.assertIn("assembly", row["not_run"])
            self.assertNotIn("word_sync", row["not_run"])
            self.assertEqual(row["source"], "production")

    def test_incomplete_exit_records_incomplete(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            rec = _recorder(tmp)
            rec.begin("input_gate")
            rec.finish(sp.cr.EXIT_INCOMPLETE)
            (row,) = _read_log(tmp / "preflight-runs.jsonl")
            self.assertEqual(row["exit_status"], "INCOMPLETE")
            self.assertEqual(
                row["checks"]["input_gate"]["verdict"],
                "INCOMPLETE")

    def test_append_only_and_absorb_normalisation(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            for _ in range(2):
                rec = _recorder(tmp)
                rec.begin("validator")
                rec.verdict("validator", "PASS")
                rec.absorb({"audio_denylist": "NO_AUDIO",
                            "spec_parity": "FINDINGS",
                            "endcard": "PASS"})
                rec.finish(0)
            rows = _read_log(tmp / "preflight-runs.jsonl")
            self.assertEqual(len(rows), 2)
            row = rows[0]
            self.assertEqual(row["exit_status"], "PASS")
            self.assertEqual(
                row["checks"]["audio_denylist"]["verdict"],
                "NOT_APPLICABLE")
            self.assertEqual(
                row["checks"]["spec_parity"]["verdict"],
                "FAIL")
            self.assertEqual(
                row["checks"]["spec_parity"]["raw_verdict"],
                "FINDINGS")
            self.assertIsNone(
                row["checks"]["endcard"]["seconds"])

    def test_finish_never_raises_on_a_bad_path(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            blocker = tmp / "blocker"
            blocker.write_text("not a directory")
            rec = sp.RunRecorder(blocker / "runs.jsonl",
                                 "production", _args(tmp))
            rec.begin("input_gate")
            rec.finish(1)  # must not raise


class FailingPreflightSubprocessTests(unittest.TestCase):
    """The Y1 regression, end to end: the real tool, failing,
    leaves exactly one run record and no seal record."""

    def _fixture(self, tmp):
        (tmp / "shotlist.json").write_text(json.dumps({
            "episode": "E99",
            "shots": [{"shot_id": "E99_01", "start": 0,
                       "end": 1}]}))
        (tmp / "pool.json").write_text("{}")
        (tmp / "cues.json").write_text("{}")
        (tmp / "assets").mkdir()
        (tmp / "stills").mkdir()

    def _run(self, tmp, *extra):
        cmd = [sys.executable, "-B", str(PREFLIGHT),
               "--shotlist", str(tmp / "shotlist.json"),
               "--pool", str(tmp / "pool.json"),
               "--cues", str(tmp / "cues.json"),
               "--assets-dir", str(tmp / "assets"),
               "--stills-dir", str(tmp / "stills"),
               "--out", str(tmp / "preflight-record.json"),
               *extra]
        return subprocess.run(cmd, capture_output=True,
                              text=True, timeout=120)

    def test_missing_narration_incomplete_writes_run_record(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            self._fixture(tmp)
            r = self._run(tmp)
            self.assertEqual(r.returncode,
                             sp.cr.EXIT_INCOMPLETE, r.stdout)
            self.assertFalse(
                (tmp / "preflight-record.json").exists())
            (row,) = _read_log(tmp / "preflight-runs.jsonl")
            self.assertEqual(row["exit_status"], "INCOMPLETE")
            self.assertEqual(row["episode"], 99)
            self.assertEqual(
                row["checks"]["input_gate"]["verdict"],
                "INCOMPLETE")
            self.assertIn("word_sync", row["not_run"])
            self.assertTrue(row["inputs"]["shotlist_sha256"])
            self.assertTrue(row["tool_sha256"])

    def test_unreadable_alignment_fails_and_records(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            self._fixture(tmp)
            (tmp / "narration.txt").write_text("locked text")
            (tmp / "alignment.json").write_text("not json")
            (tmp / "asr.json").write_text("{}")
            r = self._run(
                tmp, "--narration", str(tmp / "narration.txt"),
                "--alignment", str(tmp / "alignment.json"),
                "--asr-words", str(tmp / "asr.json"))
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertFalse(
                (tmp / "preflight-record.json").exists())
            (row,) = _read_log(tmp / "preflight-runs.jsonl")
            self.assertEqual(row["exit_status"], "FAIL")
            self.assertEqual(row["failed_layer"], "asr_binding")
            self.assertEqual(
                row["checks"]["asr_binding"]["verdict"],
                "FAIL")
            self.assertEqual(
                row["checks"]["input_gate"]["verdict"], "PASS")


    def test_face_stage_incomplete_records_mid_pipeline(self):
        # A run that dies mid-pipeline (here: the face stage,
        # whose detector cannot run in this environment)
        # still records every layer that ran before it.
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            self._fixture(tmp)
            shotlist = {"episode": "E99", "shots": [{
                "shot_id": "E99_01", "start": 0, "end": 1,
                "asset": {"file": "a.png"}}]}
            (tmp / "shotlist.json").write_text(
                json.dumps(shotlist))
            from PIL import Image
            Image.new("RGB", (8, 8)).save(tmp / "assets" / "a.png")
            (tmp / "narration.txt").write_text("locked text")
            (tmp / "alignment.json").write_text("{}")
            r = self._run(
                tmp, "--narration", str(tmp / "narration.txt"),
                "--alignment", str(tmp / "alignment.json"))
            self.assertEqual(r.returncode,
                             sp.cr.EXIT_INCOMPLETE, r.stdout)
            self.assertIn("face stage", r.stdout)
            (row,) = _read_log(tmp / "preflight-runs.jsonl")
            self.assertEqual(row["exit_status"], "INCOMPLETE")
            self.assertEqual(row["failed_layer"], "face_stage")
            self.assertEqual(
                row["checks"]["face_stage"]["verdict"],
                "INCOMPLETE")
            self.assertEqual(
                row["checks"]["input_gate"]["verdict"], "PASS")
            self.assertIn("asr_binding", row["not_run"])
            self.assertIn("validator", row["not_run"])


def _record(run_id, episode, source, checks):
    return {"kind": "preflight_run", "run_id": run_id,
            "episode": episode, "source": source,
            "started": "2026-12-10T00:00:00+00:00",
            "checks": checks}


def _entry(verdict, seconds=None):
    return {"verdict": verdict, "seconds": seconds,
            "catch": "unconfirmed"}


class BuilderTests(unittest.TestCase):
    def test_exposures_minutes_and_unconfirmed_fail(self):
        records = [
            _record("r1", 15, "production",
                    {"word_sync": _entry("PASS", 60.0)}),
            _record("r2", 15, "production",
                    {"word_sync": _entry("FAIL", 120.0)}),
            _record("r3", 15, "production",
                    {"word_sync": _entry("INCOMPLETE", 5.0)}),
        ]
        prod, replay = byl.aggregate(records, {})
        row = prod[15]["word_sync"]
        self.assertEqual(row["exposures"], 2)
        self.assertEqual(row["minutes"], 3.0)
        self.assertEqual(row["confirmed_catches"], 0)
        self.assertEqual(row["unconfirmed_fails"], 1)
        self.assertEqual(replay, {})

    def test_catch_counts_only_when_human_confirmed(self):
        records = [_record("r2", 15, "production",
                           {"word_sync": _entry("FAIL", 30.0)})]
        prod, _ = byl.aggregate(
            records, {("r2", "word_sync"): True})
        self.assertEqual(
            prod[15]["word_sync"]["confirmed_catches"], 1)
        self.assertEqual(
            prod[15]["word_sync"]["unconfirmed_fails"], 0)
        prod, _ = byl.aggregate(
            records, {("r2", "word_sync"): False})
        self.assertEqual(
            prod[15]["word_sync"]["confirmed_catches"], 0)
        self.assertEqual(
            prod[15]["word_sync"]["unconfirmed_fails"], 1)

    def test_missing_timing_renders_unknown_never_zero(self):
        records = [
            _record("r1", 15, "production",
                    {"validator": _entry("PASS", 60.0)}),
            _record("r2", 15, "production",
                    {"validator": _entry("PASS", None)}),
        ]
        prod, _ = byl.aggregate(records, {})
        self.assertIsNone(prod[15]["validator"]["minutes"])
        text = byl.render(prod, {}, 2, 0)
        self.assertIn("| validator | 2 | 2 | 0 | 0 | 0 | 2 "
                      "| unknown |", text)
        self.assertNotIn("| 0.00 |", text)

    def test_replay_never_counts_as_production(self):
        records = [_record("r9", 15, "replay",
                           {"validator": _entry("FAIL", 10.0)})]
        prod, replay = byl.aggregate(records, {})
        self.assertEqual(prod, {})
        self.assertEqual(
            replay[15]["validator"]["verdicts"]["FAIL"], 1)
        text = byl.render(prod, replay, 1, 0)
        self.assertIn("replay (not counted above)", text)

    def test_no_records_is_unknown_not_zero(self):
        text = byl.render({}, {}, 0, 0)
        self.assertIn("every cell is unknown, not zero", text)

    def test_load_records_from_directory_skips_bad_lines(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            sub = tmp / "packet" / "preflight-work"
            sub.mkdir(parents=True)
            (sub / "preflight-runs.jsonl").write_text(
                json.dumps(_record("r1", 15, "production", {}))
                + "\nnot json\n"
                + json.dumps({"kind": "other"}) + "\n")
            records, skipped = byl.load_records([tmp])
            self.assertEqual(len(records), 1)
            self.assertEqual(skipped, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
