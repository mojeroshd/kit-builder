#!/usr/bin/env python3
"""FROZEN FORMAT v1 — negative tests for check_render's post-E8 build:
per-element plate lead (section A) + the ADJUDICATED outcome model
(shora 2026-11-24, synthesis decision 2).

  * plate-lead per-element: a NumberCard fixture reproducing the
    E8_09 pattern (plate onset at its label, the value 3.77 s later
    by frame span) FAILS section A for the VALUE element while the
    label pairing passes — the old minimum-onset pairing passed
    this exact pattern. The corrected fixture (value lands within
    plate_max_lead_s of the plate's full-opacity frame) PASSes.
    Fixture level: manifest data — section A's logic is exercised
    end-to-end through the CLI; section A is a manifest gate (its
    pixel probes cannot resolve per-element timing, see the tool's
    docstring), so a data-level fixture is the honest level.
  * ADJUDICATED must-pass: the same failing fixture + a matching
    pre-registered entry (check_id + artifact hash + episode,
    recorded_on today) -> exit 0, outcome ADJUDICATED in the report
    and the outcomes JSON, the line visible, never printed as PASS.
  * ADJUDICATED must-fail: no entry -> FAIL, exit 1. An entry bound
    to a different artifact hash -> FAIL, exit 1, loud NOT-applied
    note. An entry recorded after the run date -> FAIL, exit 1.
  * ERROR: a corrupt (unreadable) manifest -> CHECK ERROR outcome
    (never a content FAIL), exit 1, outcomes JSON overall ERROR.
  * BLOCKED: a segments file naming a missing video -> pixel
    sections BLOCKED, exit 1.

Usage: python3 tools/check_render_outcome_negative_tests.py
(exit 0 = all pass)
"""
import datetime
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE / "check_render.py"


def run(args):
    return subprocess.run([sys.executable, *args], capture_output=True,
                          text=True)


def e8_09_fixture(value_from):
    """The E8_09 NumberCard geometry/timing, verbatim from E8's
    sealed manifest, with the value's onset parameterised."""
    shotlist = {"shots": [{"shot_id": "E8_09", "template": "NumberCard",
                           "duration_s": 9.733,
                           "props": {"value": "$64.5M", "label": "L",
                                     "focal": [0.5, 0.5]}}]}
    manifest = {"env": {"width": 1920, "height": 1080, "fps": 30},
                "shots": [{"shot_id": "E8_09", "elements": [
                    {"id": "E8_09:credit", "kind": "credit",
                     "bbox": {"x": 63.36, "y": 983.79, "w": 813, "h": 51.93},
                     "frames": {"from": 5, "to": 289}},
                    {"id": "E8_09:photo", "kind": "photo",
                     "bbox": {"x": 0, "y": 0, "w": 1920, "h": 1080},
                     "frames": {"from": 0, "to": 292}},
                    {"id": "E8_09:value-plate", "kind": "plate",
                     "bbox": {"x": 510.76, "y": 361.23, "w": 898.48, "h": 292.32},
                     "frames": {"from": 5, "to": 292}},
                    {"id": "E8_09:value", "kind": "text", "role": "value",
                     "plate": True, "fontSize": 160,
                     "bbox": {"x": 685.56, "y": 375.23, "w": 548.89, "h": 199.95},
                     "frames": {"from": value_from, "to": 292}},
                    {"id": "E8_09:value-label", "kind": "text",
                     "role": "value-label", "plate": True, "fontSize": 40,
                     "bbox": {"x": 534.76, "y": 595.17, "w": 850.48, "h": 44.37},
                     "frames": {"from": 9, "to": 292}},
                ]}]}
    return shotlist, manifest


def main() -> int:
    failures = []

    def expect(name, cond, detail=""):
        print(("PASS " if cond else "FAIL ") + name
              + (f" — {detail}" if detail and not cond else ""))
        if not cond:
            failures.append(name)

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        sl_p, man_p = td / "shotlist.json", td / "manifest.json"
        out_p = td / "outcomes.json"

        def run_check(value_from, extra=()):
            sl, man = e8_09_fixture(value_from)
            sl_p.write_text(json.dumps(sl))
            man_p.write_text(json.dumps(man))
            r = run([str(TOOL), "--shotlist", str(sl_p), "--manifest",
                     str(man_p), "--outcomes-out", str(out_p), *extra])
            outcomes = json.loads(out_p.read_text()) if out_p.exists() else {}
            return r, outcomes

        # --- per-element plate lead ---------------------------------
        # E8_09 pattern: plate from frame 5, label at 9, value at 118.
        r, oc = run_check(118)
        expect("plate-lead per-element: E8_09 pattern fails section A",
               r.returncode == 1 and oc.get("overall") == "FAIL"
               and oc["sections"]["A"]["outcome"] == "FAIL",
               r.stdout[-300:] + r.stderr[-200:])
        expect("plate-lead per-element: failure is the VALUE element, "
               "check_id A:E8_09:plate_lead",
               len(oc.get("failures", [])) == 1
               and oc["failures"][0]["check_id"] == "A:E8_09:plate_lead"
               and "E8_09:value" in oc["failures"][0]["line"]
               and "per-element" in oc["failures"][0]["line"],
               json.dumps(oc.get("failures"))[:300])
        # corrected: value lands 3 frames after the plate's
        # full-opacity frame (5 + 5 - 1 = 9) -> lead 0.10 s <= 0.3 s.
        r, oc = run_check(12)
        expect("plate-lead per-element: corrected timing passes",
               r.returncode == 0 and oc.get("overall") == "PASS",
               r.stdout[-300:] + r.stderr[-200:])

        # --- plate-lead: id-paired kid outside the bbox (v2.6 A4) --
        # Red-team bugC: the plate has a geometrically contained kid
        # (so the v2.5 hug-loop pairing marked it lead-checked) AND
        # an id-paired note OUTSIDE the bbox landing 6.5 s late.
        # v2.5 skipped the id-paired pass and PASSed; window_gates
        # FAILed the same files. Now check_render must FAIL too.
        sl_c = {"shots": [{"shot_id": "RT9_03", "template": "NumberCard",
                           "duration_s": 10.0,
                           "props": {
                               "value": {"text": "$5,000", "count": True,
                                         "reveal": [0.33, 2.33],
                                         "out": 10.0},
                               "label": {"text": "LATER NOTE",
                                         "reveal": [0.3, 1.0],
                                         "out": 10.0}}}]}
        man_c = {"env": {"width": 1920, "height": 1080, "fps": 30},
                 "shots": [{"shot_id": "RT9_03", "elements": [
                     {"id": "RT9_03:value-plate", "kind": "plate",
                      "bbox": {"x": 100, "y": 100, "w": 800, "h": 300},
                      "frames": {"from": 5, "to": 300}},
                     {"id": "RT9_03:value-inner", "kind": "text",
                      "role": "value", "plate": True,
                      "bbox": {"x": 124, "y": 124, "w": 752, "h": 252},
                      "frames": {"from": 10, "to": 300}},
                     {"id": "RT9_03:value-note", "kind": "text",
                      "role": "value-label", "plate": True,
                      "bbox": {"x": 1400, "y": 900, "w": 300, "h": 60},
                      "frames": {"from": 200, "to": 300}},
                 ]}]}
        sl_p.write_text(json.dumps(sl_c))
        man_p.write_text(json.dumps(man_c))
        r = run([str(TOOL), "--shotlist", str(sl_p), "--manifest",
                 str(man_p), "--outcomes-out", str(out_p)])
        oc = json.loads(out_p.read_text()) if out_p.exists() else {}
        expect("plate-lead union pairing (A4): late id-paired kid "
               "outside the bbox FAILs section A",
               r.returncode == 1 and oc.get("overall") == "FAIL"
               and any(f["check_id"] == "A:RT9_03:plate_lead"
                       and "RT9_03:value-note" in f["line"]
                       for f in oc.get("failures", [])),
               r.stdout[-300:] + json.dumps(oc.get("failures"))[:200])
        wg_p = td / "wg.json"
        r_wg = run([str(HERE / "window_gates.py"),
                    "--shotlist", str(sl_p), "--manifest", str(man_p),
                    "--out", str(wg_p)])
        wg = json.loads(wg_p.read_text())["window_gates"] \
            if wg_p.exists() else {}
        expect("plate-lead union pairing (A4): window_gates agrees "
               "(plate_lead FAIL) on the same files",
               r_wg.returncode == 1
               and (wg.get("plate_lead") or {}).get("status") == "fail",
               r_wg.stdout[-200:] + r_wg.stderr[-200:])

        # --- ADJUDICATED outcome model ------------------------------
        # hash the FAILING fixture's manifest (value_from=118), the
        # exact bytes run_check(118, ...) will write and check.
        _sl, _man = e8_09_fixture(118)
        man_hash = hashlib.sha256(
            json.dumps(_man).encode()).hexdigest()
        today = datetime.date.today().isoformat()
        entry = {"check_id": "A:E8_09:plate_lead",
                 "artifact_sha256": man_hash, "episode": "e8",
                 "reason": "test: pre-registered known defect",
                 "recorded_on": today}
        adj_p = td / "adjudications.json"

        adj_p.write_text(json.dumps([entry]))
        r, oc = run_check(118, ["--adjudications", str(adj_p)])
        expect("adjudicated: matching pre-registered entry -> exit 0, "
               "ADJUDICATED, never PASS",
               r.returncode == 0 and oc.get("overall") == "ADJUDICATED"
               and oc["sections"]["A"]["outcome"] == "ADJUDICATED"
               and "ADJUDICATED" in r.stdout and "CHECK PASS" not in r.stdout
               and len(oc.get("adjudicated", [])) == 1
               and oc["adjudicated"][0]["register_id"],
               r.stdout[-300:] + json.dumps(oc)[:300])

        r, oc = run_check(118)
        expect("adjudicated: same failure with NO entry -> FAIL, exit 1",
               r.returncode == 1 and oc.get("overall") == "FAIL",
               r.stdout[-200:])

        adj_p.write_text(json.dumps([{**entry, "artifact_sha256": "0" * 64}]))
        r, oc = run_check(118, ["--adjudications", str(adj_p)])
        expect("adjudicated: entry bound to a different artifact -> "
               "FAIL, exit 1, loud NOT-applied note",
               r.returncode == 1 and oc.get("overall") == "FAIL"
               and "NOT applied" in r.stdout,
               r.stdout[-300:])

        tomorrow = (datetime.date.today()
                    + datetime.timedelta(days=1)).isoformat()
        adj_p.write_text(json.dumps([{**entry, "recorded_on": tomorrow}]))
        r, oc = run_check(118, ["--adjudications", str(adj_p)])
        expect("adjudicated: entry recorded after the run -> FAIL, exit 1",
               r.returncode == 1 and oc.get("overall") == "FAIL"
               and "NOT applied" in r.stdout,
               r.stdout[-300:])

        # --- ERROR: corrupt input is a checker malfunction ----------
        man_p.write_text("{not json")
        r = run([str(TOOL), "--shotlist", str(sl_p), "--manifest",
                 str(man_p), "--outcomes-out", str(out_p)])
        oc = json.loads(out_p.read_text())
        expect("error: corrupt manifest -> CHECK ERROR (not FAIL), exit 1",
               r.returncode == 1 and "CHECK ERROR" in r.stdout
               and "CHECK FAIL" not in r.stdout
               and oc.get("overall") == "ERROR",
               r.stdout[-300:] + r.stderr[-200:])

        # --- BLOCKED: required evidence missing ---------------------
        sl, man = e8_09_fixture(12)
        sl_p.write_text(json.dumps(sl))
        man_p.write_text(json.dumps(man))
        seg_p = td / "segments.json"
        seg_p.write_text(json.dumps(
            [{"video": str(td / "missing.mp4"), "fps": 30,
              "shots": [{"shot_id": "E8_09", "start_frame": 0}]}]))
        r = run([str(TOOL), "--shotlist", str(sl_p), "--manifest",
                 str(man_p), "--segments", str(seg_p),
                 "--outcomes-out", str(out_p)])
        oc = json.loads(out_p.read_text())
        expect("blocked: missing segment video -> BLOCKED, exit 1",
               r.returncode == 1 and oc.get("overall") == "BLOCKED"
               and oc["sections"]["B"]["outcome"] == "BLOCKED"
               and "BLOCKED" in r.stdout,
               r.stdout[-300:] + r.stderr[-200:])

    print(f"{'ALL PASS' if not failures else 'FAILURES: ' + ', '.join(failures)}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
