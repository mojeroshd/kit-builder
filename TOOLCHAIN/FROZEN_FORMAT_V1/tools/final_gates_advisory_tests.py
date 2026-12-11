#!/usr/bin/env python3
"""Standing tests (verifier item 2, 2026-12-10): the
final_gates advisory shadow checks.

Proven here:
  * both advisory checks (small_speaker_check,
    unexpected_text_scan) appear in final_gates output on
    every run — NOT_RUN with the reason when inputs are
    absent, never a silent skip;
  * an advisory FAIL (either check, or both) does not
    change the blocking verdict: blocking_fails reads only
    the blocking check ids, and a gate run whose blocking
    legs fail for their own reasons reports the advisory
    FAIL beside them without adding to the fail count;
  * the text scan invocation is bounded: the stills map
    handed to unexpected_text_scan.py holds at most
    --text-scan-max-stills stills, evenly sampled;
  * flagged undeclared words read FAIL, a clean scan PASS,
    OCR-incomplete INCOMPLETE.

Run: python3 -B TOOLCHAIN/FROZEN_FORMAT_V1/tools/final_gates_advisory_tests.py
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
import final_gates as fg  # noqa: E402


def _args(**over):
    base = {"narration_stem": None, "bed_stem": None,
            "text_scan_manifest": None,
            "text_scan_shotlist": None,
            "text_scan_pool": None,
            "text_scan_stills_dir": None,
            "text_scan_max_stills": fg.TEXT_SCAN_DEFAULT_MAX_STILLS}
    base.update(over)
    return SimpleNamespace(**base)


def _scan_inputs(tmp, n_stills=30):
    manifest = {"shots": [{"shot_id": f"S{i:02d}",
                           "elements": []}
                          for i in range(n_stills)]}
    (tmp / "manifest.json").write_text(json.dumps(manifest))
    (tmp / "shotlist.json").write_text(json.dumps({"shots": []}))
    (tmp / "pool.json").write_text(json.dumps({"assets": {}}))
    stills = tmp / "stills"
    stills.mkdir()
    for i in range(n_stills):
        (stills / f"S{i:02d}.png").write_bytes(b"png")
    return _args(
        text_scan_manifest=str(tmp / "manifest.json"),
        text_scan_shotlist=str(tmp / "shotlist.json"),
        text_scan_pool=str(tmp / "pool.json"),
        text_scan_stills_dir=str(stills))


class AdvisoryVerdictTests(unittest.TestCase):
    def test_absent_inputs_record_not_run_with_reason(self):
        results = fg.run_advisory_checks(_args(), "spec.json")
        self.assertEqual([r["id"] for r in results],
                         list(fg.ADVISORY_CHECK_IDS))
        for r in results:
            self.assertEqual(r["verdict"], "NOT_RUN")
            self.assertIn("inputs not supplied", r["detail"])

    def test_small_speaker_fail_is_advisory_fail(self):
        def runner(cmd):
            self.assertIn("small_speaker_check.py", cmd[1])
            self.assertIn("--narration", cmd)
            self.assertIn("--bed", cmd)
            return 1, "SMALL-SPEAKER CHECK [x]: FAIL\n"
        results = fg.run_advisory_checks(
            _args(narration_stem="n.wav", bed_stem="b.wav"),
            "spec.json", runner=runner)
        self.assertEqual(results[0]["verdict"], "FAIL")

    def test_text_scan_flags_fail_clean_pass_incomplete(self):
        with tempfile.TemporaryDirectory() as td:
            args = _scan_inputs(Path(td))
            for rc, out, want in (
                    (0, "unexpected-text scan: 12 shots scanned, "
                        "2 undeclared words flagged\n"
                        "  FLAG S01: HOUSEKEEPING (conf 75)\n",
                     "FAIL"),
                    (0, "unexpected-text scan: 12 shots scanned, "
                        "0 undeclared words flagged\n", "PASS"),
                    (3, "SCAN INCOMPLETE: OCR could not run\n",
                     "INCOMPLETE"),
                    (1, "SCAN EMPTY\n", "INCOMPLETE")):
                results = fg.run_advisory_checks(
                    args, "spec.json",
                    runner=lambda cmd, rc=rc, out=out: (rc, out))
                self.assertEqual(results[1]["verdict"], want,
                                 (rc, out))

    def test_text_scan_stills_bounded_and_sampled(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            args = _scan_inputs(tmp, n_stills=30)
            seen = {}

            def runner(cmd):
                map_path = cmd[cmd.index("--stills-map") + 1]
                seen["map"] = json.loads(
                    Path(map_path).read_text())
                return 0, ("unexpected-text scan: 12 shots "
                           "scanned, 0 undeclared words "
                           "flagged\n")
            results = fg.run_advisory_checks(
                args, "spec.json", runner=runner)
            n = sum(len(v) for v in seen["map"].values())
            self.assertLessEqual(
                n, fg.TEXT_SCAN_DEFAULT_MAX_STILLS)
            # evenly sampled: the sample reaches past the
            # first shots instead of truncating to them
            self.assertTrue(any(
                int(sid[1:]) >= 20 for sid in seen["map"]))
            self.assertIn("bound 12", results[1]["detail"])

    def test_advisory_fail_never_reaches_blocking_verdict(self):
        checks = {cid: [] for cid in fg.CHECK_IDS}
        # both advisory checks FAIL; blocking legs all PASS
        def runner(cmd):
            if "small_speaker" in cmd[1]:
                return 1, "SMALL-SPEAKER CHECK [x]: FAIL\n"
            return 0, ("unexpected-text scan: 1 shots "
                       "scanned, 3 undeclared words flagged\n")
        with tempfile.TemporaryDirectory() as td:
            args = _scan_inputs(Path(td))
            args.narration_stem = "n.wav"
            args.bed_stem = "b.wav"
            results = fg.run_advisory_checks(
                args, "spec.json", runner=runner)
        self.assertEqual([r["verdict"] for r in results],
                         ["FAIL", "FAIL"])
        self.assertEqual(
            fg.blocking_fails(checks, list(fg.CHECK_IDS)), [])
        checks["black"] = ["black events"]
        self.assertEqual(
            fg.blocking_fails(checks, list(fg.CHECK_IDS)),
            ["black events"])


class FlashAdvisoryTests(unittest.TestCase):
    """Owner ruling 2026-11-30: flash is report-only.
    The producer prints flash=ADVISORY-FAIL (never
    ADVISORY-PASS), records the detail, and the failure
    never reaches the blocking verdict."""

    def test_flash_advisory_fail_token_and_detail(self):
        checks = {cid: [] for cid in fg.CHECK_IDS}
        checks["flash"] = ["flash: 9 flashes in 1 s"]
        line = fg.checks_line(checks, list(fg.CHECK_IDS))
        self.assertIn("flash=ADVISORY-FAIL", line)
        self.assertNotIn("flash=FAIL", line.replace(
            "flash=ADVISORY-FAIL", ""))
        self.assertEqual(
            fg.blocking_fails(checks, list(fg.CHECK_IDS)),
            [])
        checks["flash"] = []
        line = fg.checks_line(checks, list(fg.CHECK_IDS))
        self.assertIn("flash=PASS", line)
        self.assertNotIn("ADVISORY-PASS", line)

    def test_flash_fail_beside_blocking_fail_not_counted(
            self):
        checks = {cid: [] for cid in fg.CHECK_IDS}
        checks["flash"] = ["flash: strobe"]
        checks["black"] = ["black events"]
        self.assertEqual(
            fg.blocking_fails(checks, list(fg.CHECK_IDS)),
            ["black events"])
        self.assertEqual(fg.ADVISORY_CHECKS, {"flash"})


class AdvisoryOutputTests(unittest.TestCase):
    def _run_gate(self, extra):
        with tempfile.TemporaryDirectory() as td:
            r = subprocess.run(
                [sys.executable, "-B", str(HERE / "final_gates.py"),
                 str(Path(td) / "nope.mp4"),
                 "--plan-frames", "100", *extra],
                capture_output=True, text=True)
        return r

    def test_both_checks_appear_in_gate_output(self):
        r = self._run_gate([])
        self.assertEqual(r.returncode, 1)  # blocking: no file
        self.assertIn("advisory: small_speaker_check=NOT_RUN "
                      "unexpected_text_scan=NOT_RUN", r.stdout)
        self.assertIn("advisory_detail: small_speaker_check:",
                      r.stdout)
        self.assertIn("advisory_detail: unexpected_text_scan:",
                      r.stdout)

    def test_advisory_fail_beside_blocking_fail_not_counted(self):
        # garbage stems make small_speaker_check really FAIL;
        # the blocking fail count is the missing file's own,
        # unchanged by the advisory verdict beside it
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            (tmp / "n.wav").write_bytes(b"not audio")
            (tmp / "b.wav").write_bytes(b"not audio")
            extra = ["--narration-stem", str(tmp / "n.wav"),
                     "--bed-stem", str(tmp / "b.wav")]
            with_advisory = self._run_gate(extra)
        without = self._run_gate([])
        self.assertIn("small_speaker_check=FAIL",
                      with_advisory.stdout)
        import re
        count = lambda s: re.search(
            r"FINAL GATES FAIL \((\d+)\)", s).group(1)
        self.assertEqual(count(with_advisory.stdout),
                         count(without.stdout))
        self.assertEqual(with_advisory.returncode, 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
