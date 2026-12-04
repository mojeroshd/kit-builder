#!/usr/bin/env python3
"""ROOT-FIX BATCH 2, ITEM 1 — claims-value binding: planted-
defect proofs (standing rule: every successful attack
becomes a standing test).

Before this batch the validator checked only that a chart
point's claim id was a non-empty string (the sweep's V:3544
finding): the id was never resolved against the claim ledger
and no plotted value was ever compared to the ledger row's
value. Two external audits + the prose-only sweep converged
on it as the #1 gap. The binding now lives in
validate_shotlist.check_claim_bindings (--claims).

Proofs:
  REAL LEDGER, BOUND VALUE (module level, E11's own ledger):
    a point displaying $41.3M bound to E11 C13 (the row
    states $41,340,181) -> PASS; the exact value 41340181
    -> PASS.
  ONE DIGIT ALTERED: the same point at $42.3M -> FAIL.
  NONEXISTENT ID: claim C99 against E11's ledger -> FAIL.
  E14's REAL CHART SET (fixtures copied verbatim from the
    episode/e14 packet): DualLineChart2 / ShareDonut2 /
    TimelineChart2 shots against E14's real ledger -> PASS,
    with the binding count asserted at 0 — E14's successor
    charts declare no claim ids, so the honest verdict is
    "nothing bound, nothing falsely verified"; the teeth
    are the fixture cases above and below.
  END-TO-END (the real validator, gold-price ALC fixture):
    correct values + the fixture ledger -> PASS;
    one point's value altered by one digit -> FAIL naming
    item 1; a nonexistent claim id -> FAIL; an EPISODE
    shotlist's bindings with no --claims supplied ->
    INCOMPLETE, never a pass; the same bindings in an
    episode-less fixture (the edge-grid shape) do not
    raise the incomplete.

Usage: python3 tools/claim_binding_negative_tests.py
Exit 0 when every expectation holds.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))

import validate_shotlist as vs  # noqa: E402

FAILURES = []


def expect(name, cond, detail=""):
    print(f"{'PASS' if cond else 'FAIL'}  {name}"
          f"{' — ' + detail if detail else ''}")
    if not cond:
        FAILURES.append(name)


class V:
    """A Violations-shaped accumulator for module-level calls."""

    def __init__(self):
        self.items = []
        self.incomplete = []

    def add(self, msg):
        self.items.append(msg)

    def add_incomplete(self, msg):
        self.incomplete.append(msg)


def one_shot(element):
    return {"shot_id": "T1", "template": "AnimatedLineChart",
            "props": {"chart": {"points": [element]}}}


# --- Real ledger, bound values (E11) -------------------------
e11_ledger, e11_dups = vs.load_claim_ledger(
    ROOT / "docs/ledger/task/e11-morgan-belmont/claim-ledger.csv")
expect("E11 ledger loads with no duplicate ids", not e11_dups,
       f"dups={e11_dups}")

v = V()
n = vs.check_claim_bindings(
    v, one_shot({"value": 41.3, "valueText": "$41.3M",
                 "claim": "C13"}), e11_ledger)
expect("E11 C13 bound point $41.3M (row states $41,340,181) "
       "PASSes", n == 1 and not v.items, "; ".join(v.items))

v = V()
vs.check_claim_bindings(
    v, one_shot({"value": 41340181, "claim": "C13"}), e11_ledger)
expect("E11 C13 bound point at the exact value PASSes",
       not v.items, "; ".join(v.items))

v = V()
vs.check_claim_bindings(
    v, one_shot({"value": 42.3, "valueText": "$42.3M",
                 "claim": "C13"}), e11_ledger)
expect("one digit altered ($42.3M vs the row's $41,340,181) "
       "FAILs", len(v.items) == 1
       and "item 1" in v.items[0], "; ".join(v.items))

v = V()
vs.check_claim_bindings(
    v, one_shot({"value": 41.3, "valueText": "$41.3M",
                 "claim": "C99"}), e11_ledger)
expect("nonexistent claim id FAILs", len(v.items) == 1
       and "does not resolve" in v.items[0], "; ".join(v.items))

# --- E14's real chart set ------------------------------------
e14_ledger, e14_dups = vs.load_claim_ledger(
    HERE / "claim_binding_fixtures" / "e14-claim-ledger.csv")
e14_charts = json.loads(
    (HERE / "claim_binding_fixtures" / "e14-charts.json")
    .read_text())["shots"]
v = V()
total = 0
for s in e14_charts:
    total += vs.check_claim_bindings(v, s, e14_ledger)
expect("E14's real chart set PASSes against its real ledger",
       not v.items, "; ".join(v.items))
expect("E14's charts declare 0 claim bindings (coverage "
       "honesty: the pass verifies nothing unbound)",
       total == 0, f"bindings={total}")

# --- End-to-end validator runs -------------------------------
LEDGER = (
    "claim_id,claim,source,status\n"
    "C50,\"The official price of gold in 1792 was $19.39 "
    "an ounce\",fixture,verified\n"
    "C14,\"The official price in 1837 was $20.67 an ounce\","
    "fixture,verified\n"
    "C28,\"The price was raised to $35.00 an ounce\",fixture,"
    "verified\n"
    "C51,\"The 1971 price was 38 dollars an ounce\",fixture,"
    "verified\n"
    "C52,\"The 1973 price was $42.22 an ounce\",fixture,"
    "verified\n")

POINTS = [
    {"x": 1792, "label": "1792", "value": 19.39,
     "valueText": "$19.39", "claim": "C50"},
    {"x": 1837, "label": "1837", "value": 20.67,
     "claim": "C14"},
    {"x": 1934, "label": "1934", "value": 35,
     "valueText": "$35.00", "claim": "C28"},
    {"x": 1971, "label": "1971", "value": 38, "claim": "C51"},
    {"x": 1973, "label": "1973", "value": 42.22,
     "valueText": "$42.22", "claim": "C52"},
]


def alc_shotlist(points):
    props = {
        "source": "Fixture · Public record",
        "title": {"text": "THE OFFICIAL PRICE OF GOLD",
                  "reveal": [0.3, 0.9], "out": 8},
        "chart": {"reveal": [0.4, 4.4], "out": 8, "unit": "$",
                  "points": points},
    }
    return {"shots": [{
        "shot_id": "T-ALC", "template": "AnimatedLineChart",
        "start": 0.0, "end": 8.0, "duration_s": 8.0,
        "narration": {"cue_id": "C01"}, "asset_id": "A1",
        "asset": {"file": "a1.jpg"}, "props": props}]}


def run_validator(td, shotlist, with_claims=True):
    cues = {"spans": [{"id": "C01", "span_start": 0.0,
                       "span_end": 8.0}]}
    (td / "cues.json").write_text(json.dumps(cues))
    p = td / "shotlist.json"
    p.write_text(json.dumps(shotlist))
    cmd = [sys.executable, str(HERE / "validate_shotlist.py"),
           "--shotlist", str(p), "--pool", str(td / "pool.json"),
           "--cues", str(td / "cues.json"),
           "--assets-dir", str(td / "assets"),
           "--narration", str(td / "narr.txt")]
    if with_claims:
        cmd += ["--claims", str(td / "claim-ledger.csv")]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    (td / "assets").mkdir()
    from PIL import Image as _Image
    _Image.new("RGB", (100, 100), (90, 80, 70)).save(
        td / "assets" / "a1.jpg")
    pool = {"assets": {"A1": {
        "file": "a1.jpg", "verdict": "PASS",
        "license": "Public domain", "narration_line": "fixture",
        "credit": "Public domain"}}}
    (td / "pool.json").write_text(json.dumps(pool))
    (td / "narr.txt").write_text("fixture\n")
    (td / "claim-ledger.csv").write_text(LEDGER)

    rc, out = run_validator(td, alc_shotlist(POINTS))
    expect("end-to-end: correct bound values PASS",
           rc == 0, out[-400:])

    altered = json.loads(json.dumps(POINTS))
    altered[4]["value"] = 42.32
    altered[4]["valueText"] = "$42.32"
    rc, out = run_validator(td, alc_shotlist(altered))
    expect("end-to-end: one digit altered FAILs naming item 1",
           rc != 0 and "item 1" in out, out[-400:])

    ghost = json.loads(json.dumps(POINTS))
    ghost[0]["claim"] = "C77"
    rc, out = run_validator(td, alc_shotlist(ghost))
    expect("end-to-end: nonexistent claim id FAILs",
           rc != 0 and "does not resolve" in out, out[-400:])

    ep_shotlist = alc_shotlist(POINTS)
    ep_shotlist["episode"] = "e99-fixture"
    rc, out = run_validator(td, ep_shotlist,
                            with_claims=False)
    expect("end-to-end: an EPISODE shotlist's bindings "
           "without --claims are INCOMPLETE, never a pass",
           rc != 0 and "INCOMPLETE" in out, out[-400:])

    rc, out = run_validator(td, alc_shotlist(POINTS),
                            with_claims=False)
    expect("end-to-end: an episode-less fixture's bindings "
           "without --claims do not raise the incomplete "
           "(the edge-grid shape: claim ids as grammar "
           "data, no ledger in existence)",
           "claims-value binding" not in out, out[-400:])

print()
if FAILURES:
    print(f"{len(FAILURES)} expectation(s) FAILED")
    sys.exit(1)
print("all claim-binding expectations hold")
