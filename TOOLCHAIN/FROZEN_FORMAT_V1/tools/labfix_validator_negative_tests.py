#!/usr/bin/env python3
"""Lab template-fix programme, Stage 1 — VALIDATOR negative
tests (fix-design v2: A1/A2/A3/A4/A7/A12).

Every FAIL case is asserted to fail FOR THE NEW RULE: the
case matches a distinctive LABFIX substring of the violation
message, not merely a non-zero exit. The fully-correct bound
chart must PASS clean (exit 0, --narration supplied, so no
INCOMPLETE). A3 is driven in-process with a synthetic table
(the shipped SUPERSEDED_TEMPLATES carries exactly the
successors landed so far — Stage 2 populates it per landing). The
A7 F-1 specimen is LAB_06's retired caption: the lab record
(docs/ledger/task/lab-screen-2026-12/lab-record.md, F-1)
preserves it truncated at "FIVE OF EVERY TWENTY-FIVE SQUARES
— ONE "… and counts it at 64 chars; the fixture reconstructs
it at exactly 64 chars from the shot's own words — it fits
the old 70-char validator cap and fails the layout's own fit
at both resolutions, which is the F-1 defect class.

Run: python3 -B tools/labfix_validator_negative_tests.py
"""
import copy
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
VALIDATOR = HERE / "validate_shotlist.py"
PACKET = HERE.parent.parent.parent / "docs" / "ledger" \
    / "task" / "lab-screen-2026-12"
sys.path.insert(0, str(HERE))
import validate_shotlist as vs  # noqa: E402

FAILS = []


def expect(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name
          + (f" — {detail}" if detail and not cond else ""))
    if not cond:
        FAILS.append(name)


CUE_TEXT = ("Local deposits brought fifty eight point six "
            "million dollars while farming costs took forty "
            "point five million dollars and this one was "
            "counted last before the total reached ninety "
            "nine point one million dollars")

TITLE = {"text": "A CHART TITLE", "reveal": [0.3, 0.9],
         "out": 9.8}


def good_shotlist():
    flow = {
        "reveal": [0.4, 2.2], "out": 9.8,
        "sources": [
            {"label": "LOCAL DEPOSITS", "value": 58.6,
             "valueText": "$58.6M", "cue": "C01",
             "anchor": "fifty eight point six million dollars",
             "anchor_onset_s": 1.0, "reveal": [1.0, 2.0]},
            {"label": "FARMING COSTS", "value": 40.5,
             "valueText": "$40.5M", "cue": "C01",
             "anchor": "forty point five million dollars",
             "anchor_onset_s": 4.0, "reveal": [4.0, 5.0]}],
        "target": {"label": "TOTAL FUNDS", "value": 99.1,
                   "valueText": "$99.1M", "cue": "C01",
                   "anchor": "ninety nine point one million "
                             "dollars",
                   "anchor_onset_s": 7.0, "reveal": [7.0, 8.0]}}
    return {"shots": [{
        "shot_id": "T-MoneyFlow", "template": "MoneyFlow",
        "start": 0.0, "end": 10.0, "duration_s": 10.0,
        "narration": {"cue_id": "C01"}, "asset_id": "A1",
        "asset": {"file": "a1.jpg"},
        "props": {"title": copy.deepcopy(TITLE), "flow": flow,
                  "source": "Fixture Census · Public record",
                  "focal": {"x": 0.5, "y": 0.5}}}]}


def m3_shotlist(residual=None, fine=False):
    """The A4 M3 specimen shape: components displayed at the
    claim's precision do not sum to the displayed total."""
    s1 = {"label": "BELMONT HOUSE", "value": 58.65,
          "valueText": "$58.65M"} if fine else \
        {"label": "BELMONT HOUSE", "value": 58.6,
         "valueText": "$58.6M"}
    flow = {"reveal": [0.4, 2.2], "out": 9.8,
            "sources": [s1,
                        {"label": "MORGAN HOUSE", "value": 58.5,
                         "valueText": "$58.5M"},
                        {"label": "GOLD IMPORTS", "value": 65.1,
                         "valueText": "$65.1M"}],
            "target": {"label": "THE RESERVE", "value": 182.3,
                       "valueText": "$182.3M"}}
    if residual is not None:
        flow["residual"] = {"valueText": residual}
    return {"shots": [{
        "shot_id": "T-MoneyFlow", "template": "MoneyFlow",
        "start": 0.0, "end": 10.0, "duration_s": 10.0,
        "narration": {"cue_id": "C01"}, "asset_id": "A1",
        "asset": {"file": "a1.jpg"},
        "props": {"title": copy.deepcopy(TITLE), "flow": flow,
                  "source": "Fixture Census · Public record",
                  "focal": {"x": 0.5, "y": 0.5}}}]}


POOL = {"assets": {"A1": {"file": "a1.jpg", "verdict": "PASS",
                          "license": "Public domain",
                          "narration_line": "fixture",
                          "credit": "Public domain",
                          "width": 100, "height": 100}}}
CUES = {"spans": [{"id": "C01", "span_start": 0.0,
                   "span_end": 10.0, "text": CUE_TEXT}]}


def run_validator(shotlist, cues=None, pool=None, tmp=None):
    tmp = Path(tmp)
    sp = tmp / "s.json"
    sp.write_text(json.dumps(shotlist))
    pp = tmp / "p.json"
    pp.write_text(json.dumps(pool if pool is not None else POOL))
    cp = tmp / "c.json"
    cues = cues if cues is not None else CUES
    cp.write_text(json.dumps(cues))
    np_ = tmp / "n.txt"
    np_.write_text("\n".join(
        s.get("text", "") for s in cues["spans"]) + "\n")
    r = subprocess.run(
        [sys.executable, str(VALIDATOR), "--shotlist", str(sp),
         "--pool", str(pp), "--cues", str(cp),
         "--narration", str(np_)],
        capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def case(name, shotlist, fragment, cues=None, pool=None,
         tmp=None):
    rc, out = run_validator(shotlist, cues=cues, pool=pool,
                            tmp=tmp)
    expect(name, rc != 0 and fragment in out,
           f"rc={rc}, wanted {fragment!r} in output:\n{out}")


with tempfile.TemporaryDirectory() as tmp:
    # ---- the fully-correct bound chart PASSES clean ----
    rc, out = run_validator(good_shotlist(), tmp=tmp)
    expect("good bound MoneyFlow passes (exit 0)",
           rc == 0 and "VALIDATOR PASS" in out,
           f"rc={rc}:\n{out}")

    # ---- A1: swapped anchors (profit<->costs style) ----
    sl = good_shotlist()
    srcs = sl["shots"][0]["props"]["flow"]["sources"]
    srcs[0]["anchor"], srcs[1]["anchor"] = \
        srcs[1]["anchor"], srcs[0]["anchor"]
    case("A1 swapped anchors fail (numeric mismatch)", sl,
         "LABFIX-A1 anchor-numeric-mismatch", tmp=tmp)

    # ---- A1: anchor not in the cue ----
    sl = good_shotlist()
    sl["shots"][0]["props"]["flow"]["target"]["anchor"] = \
        "one hundred point five million dollars"
    case("A1 anchor not in cue fails", sl,
         "LABFIX-A1 anchor-not-in-cue", tmp=tmp)

    # ---- A1: numeric anchor mismatch (anchor of the other
    # element, value disagrees) ----
    sl = good_shotlist()
    sl["shots"][0]["props"]["flow"]["sources"][0]["anchor"] = \
        "forty point five million dollars"
    case("A1 numeric anchor mismatch fails", sl,
         "LABFIX-A1 anchor-numeric-mismatch", tmp=tmp)

    # ---- A1: exclusivity — the same (cue, anchor) keys two
    # elements ----
    sl = good_shotlist()
    flow = sl["shots"][0]["props"]["flow"]
    flow["sources"][1]["anchor"] = flow["sources"][0]["anchor"]
    flow["sources"][1]["value"] = 58.6
    flow["sources"][1]["valueText"] = "$58.6M"
    flow["target"]["value"] = 117.2
    flow["target"]["valueText"] = "$117.2M"
    for f in ("cue", "anchor", "anchor_onset_s", "reveal"):
        flow["target"].pop(f, None)
    case("A1 duplicate anchor fails (exclusivity)", sl,
         "LABFIX-A1 anchor-not-exclusive", tmp=tmp)

    # ---- A1: deictic anchor is unanchorable ----
    sl = good_shotlist()
    sl["shots"][0]["props"]["flow"]["sources"][0]["anchor"] = \
        "this one"
    case("A1 deictic anchor fails", sl,
         "LABFIX-A1 anchor-deictic", tmp=tmp)

    # ---- A1: partial binding is a violation ----
    sl = good_shotlist()
    del sl["shots"][0]["props"]["flow"]["sources"][0]["reveal"]
    case("A1 partial binding fails", sl,
         "LABFIX-A1 incomplete-binding", tmp=tmp)

    # ---- A2: element starts later than onset + late_tol ----
    sl = good_shotlist()
    sl["shots"][0]["props"]["flow"]["sources"][0]["reveal"] = \
        [2.5, 3.5]
    case("A2 late element start fails", sl,
         "LABFIX-A2 reveal-late", tmp=tmp)

    # ---- A2: draw over the cap ----
    sl = good_shotlist()
    sl["shots"][0]["props"]["flow"]["sources"][0]["reveal"] = \
        [1.0, 4.0]
    case("A2 draw over cap fails", sl,
         "LABFIX-A2 draw-over-cap", tmp=tmp)

    # ---- A12: tail freeze — narration runs on past the last
    # bound element with no later beat ----
    sl = good_shotlist()
    shot = sl["shots"][0]
    shot["end"] = 16.0
    shot["duration_s"] = 16.0
    shot["props"]["flow"]["out"] = 15.8
    shot["props"]["title"]["out"] = 15.8
    cues16 = {"spans": [{"id": "C01", "span_start": 0.0,
                         "span_end": 16.0, "text": CUE_TEXT}]}
    case("A12 tail freeze fails", sl, "LABFIX-A12 tail-freeze",
         cues=cues16, tmp=tmp)

    # ---- A4: mixed units ----
    sl = good_shotlist()
    sl["shots"][0]["props"]["flow"]["sources"][1][
        "valueText"] = "$40.5K"
    case("A4 mixed units fail", sl, "LABFIX-A4 mixed-units",
         tmp=tmp)

    # ---- A4: residual unshown / shown ----
    case("A4 residual unshown fails", m3_shotlist(),
         "LABFIX-A4 residual-unshown", tmp=tmp)
    rc, out = run_validator(m3_shotlist(residual="$0.1M"),
                            tmp=tmp)
    expect("A4 residual shown passes (exit 0)",
           rc == 0 and "VALIDATOR PASS" in out,
           f"rc={rc}:\n{out}")

    # ---- A4: component at finer precision than the total ----
    case("A4 finer component precision fails",
         m3_shotlist(residual="$0.1M", fine=True),
         "LABFIX-A4 component-precision", tmp=tmp)

    # ---- A7: the F-1 specimen (LAB_06's retired 64-char
    # caption) fails the dual-resolution envelope; the landed
    # 33-char caption passes ----
    packet = json.loads((PACKET / "shotlist.json").read_text())
    lab06 = copy.deepcopy(next(
        s for s in packet["shots"] if s["shot_id"] == "LAB_06"))
    lab_pool_doc = json.loads((PACKET / "pool.json").read_text())
    lab_pool = {"assets": {
        "doc-plan-capital":
            lab_pool_doc["assets"]["doc-plan-capital"]}}
    bounds = [112.18, 116.065, 119.95, 123.835, 127.72]
    lab_cues = {"spans": [
        {"id": f"LAB_0{22 + i}", "span_start": bounds[i],
         "span_end": bounds[i + 1]} for i in range(4)]}
    f1_caption = ("FIVE OF EVERY TWENTY-FIVE SQUARES — ONE "
                  "FIFTH OF EVERY BANK ROWS")
    assert len(f1_caption) == 64, len(f1_caption)
    lab06["props"]["caption"]["text"] = f1_caption
    case("A7 F-1 specimen caption fails dual-resolution",
         {"shots": [lab06]}, "LABFIX-A7",
         cues=lab_cues, pool=lab_pool, tmp=tmp)
    lab06_ok = copy.deepcopy(next(
        s for s in packet["shots"] if s["shot_id"] == "LAB_06"))
    rc, out = run_validator({"shots": [lab06_ok]},
                            cues=lab_cues, pool=lab_pool,
                            tmp=tmp)
    expect("A7 landed LAB_06 caption passes (exit 0)",
           rc == 0 and "VALIDATOR PASS" in out,
           f"rc={rc}:\n{out}")

# ---- A3 in-process, synthetic table ----
v = vs.Violations()
shots = [{"shot_id": "X1", "template": "MoneyFlow"}]
vs.check_superseded(v, shots, 14,
                    {"MoneyFlow": ("MoneyFlow2", 14)})
expect("A3 refuses the original at the from-episode",
       bool(v) and "LABFIX-A3 superseded" in v.items[0]
       and "MoneyFlow2" in v.items[0],
       f"items={v.items}")
v = vs.Violations()
vs.check_superseded(v, shots, 13,
                    {"MoneyFlow": ("MoneyFlow2", 14)})
expect("A3 allows the original below the from-episode",
       not v, f"items={v.items}")
expect("A3 shipped table carries exactly the landed successors",
       vs.SUPERSEDED_TEMPLATES == {"MoneyFlow": ("MoneyFlow2", 14),
                                   "DualLineChart": ("DualLineChart2", 14),
                                   "TimelineChart": ("TimelineChart2", 14),
                                   "ShareDonut": ("ShareDonut2", 14),
                                   "UnitGrid": ("UnitGrid2", 14),
                                   "SlopeChart": ("SlopeChart2", 14),
                                   "TimeBreakdown": ("TimeBreakdown2", 14),
                                   "WaterfallChart": ("WaterfallChart2", 14)})
_missing_succ = sorted(vs.SUCCESSOR_TEMPLATES
                       - vs.REAL_IMAGE_TEMPLATES)
expect("first-reveal rule: every successor is a real-image "
       "template (lab-2 screen finding)",
       not _missing_succ, f"missing={_missing_succ}")
_missing_chart = sorted(vs.CHART_TEMPLATES
                        - vs.REAL_IMAGE_TEMPLATES)
expect("first-reveal rule: every chart template is a "
       "real-image template",
       not _missing_chart, f"missing={_missing_chart}")
tup = vs.derivation_tuple()
expect("A7 derivation tuple carries both resolutions + hash",
       tup["resolutions"] == [[1920, 1080], [960, 540]]
       and bool(tup["font_metrics_sha256"]),
       f"tuple={tup}")

print()
if FAILS:
    print(f"{len(FAILS)} FAILING: {FAILS}")
    sys.exit(1)
print("ALL PASS")
