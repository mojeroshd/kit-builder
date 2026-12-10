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

    def add(self, msg, **_kw):
        self.items.append(msg)

    def add_incomplete(self, msg, **_kw):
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
    # WS3: claim-bound data judged against a real ledger
    # must declare its episode identity (missing identity
    # aborts); e14 keeps coverage/banned era checks off.
    return {"episode": "e14-fixture", "shots": [{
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

    lab_shotlist = alc_shotlist(POINTS)
    del lab_shotlist["episode"]
    rc, out = run_validator(td, lab_shotlist,
                            with_claims=False)
    expect("end-to-end: an episode-less fixture's bindings "
           "without --claims do not raise the incomplete "
           "(the edge-grid shape: claim ids as grammar "
           "data, no ledger in existence)",
           "claims-value binding" not in out, out[-400:])

# ============================================================
# ROUND 3 — designated values (fix 1), row status (P10a),
# NumberCard binding (P10b), coverage (fix 1b), the
# NumberCard2 family dispatch (P11).
# ============================================================

# --- Designated-value mode (fix 1) ---------------------------
DESIGNATED_LEDGER = (
    "claim_id,claim,source,status,claim_value\n"
    "C01,\"The Sherman Act of July 14 1890 required the "
    "Treasury to buy 4.5 million ounces of silver a month\","
    "fixture,verified,4500000\n"
    "C02,\"A row whose designated value was never "
    "recorded\",fixture,verified,\n")
with tempfile.TemporaryDirectory() as td:
    p = Path(td) / "designated.csv"
    p.write_text(DESIGNATED_LEDGER)
    (d_nums, d_dups, d_des, d_status,
     d_sup, d_q) = vs.load_claim_ledger_full(p)

v = V()
vs.check_claim_bindings(
    v, one_shot({"value": 1890, "claim": "C01"}), d_nums)
expect("legacy mode: 1890 passes against C01 via the "
       "statute date in the row text (the documented "
       "whole-row behaviour the attack used)",
       not v.items, "; ".join(v.items))

v = V()
vs.check_claim_bindings(
    v, one_shot({"value": 1890, "claim": "C01"}), d_nums,
    designated=d_des, status=d_status, superseded=d_sup,
    episode_num=15)
expect("designated mode: the 1890 attack FAILs — the "
       "row designates 4500000, not its statute date",
       len(v.items) == 1 and "designates" in v.items[0],
       "; ".join(v.items))

v = V()
vs.check_claim_bindings(
    v, one_shot({"value": 4500000, "claim": "C01"}), d_nums,
    designated=d_des, status=d_status, superseded=d_sup,
    episode_num=15)
expect("designated mode: the designated value PASSes",
       not v.items, "; ".join(v.items))

v = V()
vs.check_claim_bindings(
    v, one_shot({"value": 12, "claim": "C02"}), d_nums,
    designated=d_des, status=d_status, superseded=d_sup,
    episode_num=15)
expect("designated mode: binding to a row with no "
       "designated value FAILs",
       len(v.items) == 1
       and "no designated claim_value" in v.items[0],
       "; ".join(v.items))

# --- Row status (P10a), against E14's REAL ledger ------------
(e14_nums, _d, e14_des, e14_status,
 e14_sup, e14_q) = vs.load_claim_ledger_full(
    HERE / "claim_binding_fixtures" / "e14-claim-ledger.csv")
expect("E14's fixture ledger carries no claim_value "
       "column (designated map is None — the era key, "
       "not the data, decides the mode)",
       e14_des is None)

v = V()
vs.check_claim_bindings(
    v, one_shot({"value": 65.0, "valueText": "$65.0M",
                 "claim": "C12"}), e14_nums,
    status=e14_status, superseded=e14_sup)
expect("P10a: $65.0M FAILs against C12 — the row that "
       "REPLACED it (superseded value, legacy mode)",
       len(v.items) == 1 and "SUPERSEDES" in v.items[0],
       "; ".join(v.items))

v = V()
vs.check_claim_bindings(
    v, one_shot({"value": 25, "valueText": "25%",
                 "claim": "C27"}), e14_nums,
    status=e14_status, superseded=e14_sup)
expect("P10a: a value from dropped row C27 FAILs "
       "(the row's status refuses it)",
       len(v.items) == 1 and "dropped" in v.items[0],
       "; ".join(v.items))

v = V()
vs.check_claim_bindings(
    v, one_shot({"value": 158, "claim": "C19"}), e14_nums,
    status=e14_status, superseded=e14_sup)
expect("P10a control: corrected row C19 still binds "
       "its standing value (158 suspensions)",
       not v.items, "; ".join(v.items))

v = V()
vs.check_claim_bindings(
    v, one_shot({"value": 500, "claim": "C19"}), e14_nums,
    status=e14_status, superseded=e14_sup)
expect("P10a: the corrected-away 500 FAILs against C19",
       len(v.items) == 1 and "SUPERSEDES" in v.items[0],
       "; ".join(v.items))

# --- NumberCard values are bindable (P10b) -------------------
def card_shot(value_dict, template="NumberCard2"):
    return {"shot_id": "T9", "template": template,
            "props": {"value": value_dict}}


v = V()
n = vs.check_claim_bindings(
    v, card_shot({"text": "$41,340,181", "claim": "C13"}),
    e11_ledger)
expect("P10b: a NumberCard value dict binds and "
       "verifies (its own text is the displayed figure)",
       n == 1 and not v.items, "; ".join(v.items))

v = V()
vs.check_claim_bindings(
    v, card_shot({"text": "$65,000,000", "claim": "C12"}),
    e14_nums, status=e14_status, superseded=e14_sup)
expect("P10b: E14_04's card set to $65,000,000 against "
       "C12 FAILs (the report's planted figure now fires)",
       len(v.items) == 1 and "SUPERSEDES" in v.items[0],
       "; ".join(v.items))

# --- Coverage (fix 1b) ---------------------------------------
v = V()
n_unc = vs.check_claim_coverage(v, {
    "shot_id": "E15_01", "template": "DualLineChart2",
    "props": {"series": {"points": [{"t": 0, "value": 100},
                                    {"t": 1, "value": 90,
                                     "claim": "C01"}]}}})
expect("coverage: an unbound chart point is INCOMPLETE "
       "(episode-15 rule)", n_unc == 1
       and len(v.incomplete) == 1, "; ".join(v.incomplete))

v = V()
n_unc = vs.check_claim_coverage(v, card_shot(
    {"text": "$5,000,000"}))
expect("coverage: a NumberCard2 value with no claim id "
       "is INCOMPLETE", n_unc == 1
       and len(v.incomplete) == 1, "; ".join(v.incomplete))

v = V()
n_unc = vs.check_claim_coverage(v, {
    "shot_id": "E15_02", "template": "KineticStatement",
    "props": {"statement": {
        "text": "In 1893 the chain tightened.",
        "words": [{"text": "1893", "value": 1893}],
        "groups": []},
        "timeline": {"milestones": [
            {"label": "JAN 1894"},
            {"label": "$74.1M · JAN 1894",
             "claim": "C01"}]}}})
expect("coverage: narration word data and bare dates "
       "are not figures; a bound money milestone is "
       "covered", n_unc == 0 and not v.incomplete,
       "; ".join(v.incomplete))

# --- P11: NumberCard2 receives the NumberCard rules ----------
import build_stills_pack as bsp  # noqa: E402

qs = bsp.build_questions(
    {"shots": [{"shot_id": "E15_03", "elements": [
        {"id": "E15_03:value", "kind": "text",
         "text": "$41,340,181"},
        {"id": "E15_03:value-label", "kind": "text",
         "text": "LEFT IN THE RESERVE"}]}]},
    {"shots": [{"shot_id": "E15_03",
                "template": "NumberCard2"}]},
    {"spans": []},
    {"E15_03": [("mid", Path("key.png"))]})
expect("P11: the stills-pack probes ask the amount "
       "question for NumberCard2 (family dispatch)",
       len(qs) == 1 and "amount" in qs[0]["question"]
       and qs[0]["expected"]["amount"] == "$41,340,181",
       json.dumps(qs)[:200])

# --- P11 end-to-end: the validator's NumberCard rules
# reach NumberCard2 (the report's 10 one-field mutations
# produced 0 violations on the pre-fix dispatch) --------
def card2_shotlist(value_text, with_asset=True):
    shot = {
        "shot_id": "T-NC2", "template": "NumberCard2",
        "start": 0.0, "end": 8.0, "duration_s": 8.0,
        "narration": {"cue_id": "C01"},
        "props": {
            "source": "Fixture · Public record",
            "value": {"text": value_text,
                      "count": {"from": 0, "to": 100,
                                "duration_s": 2.0,
                                "at": [0.5, 2.5]},
                      "reveal": [0.3, 0.9], "out": 8},
            "label": {"text": "LEFT IN THE RESERVE",
                      "reveal": [1.0, 1.6], "out": 8}}}
    if with_asset:
        shot["asset_id"] = "A1"
        shot["asset"] = {"file": "a1.jpg"}
    return {"shots": [shot]}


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
    cues = {"spans": [{"id": "C01", "span_start": 0.0,
                       "span_end": 8.0}]}
    (td / "cues.json").write_text(json.dumps(cues))

    rc, out = run_validator(
        td, card2_shotlist("$1,000,000,000,000,000,000"))
    expect("P11 end-to-end: a NumberCard2 value over the "
           "character cap FAILs like a NumberCard's",
           rc != 0 and "value over" in out, out[-300:])

    rc, out = run_validator(
        td, card2_shotlist("$41,340,181", with_asset=False))
    expect("P11 end-to-end: a NumberCard2 with no asset "
           "FAILs the asset requirement",
           rc != 0 and "NumberCard2 requires an asset" in out,
           out[-300:])

# ============================================================
# VERIFICATION ROUND (2026-12-05) — props-level claim
# keys (item 2), qualifier binding (item 3, strictness
# per the second extension), the status ALLOWLIST
# (item 5).
# ============================================================

# --- Item 2: a claim key at props level binds ---------
v = V()
n = vs.check_claim_bindings(
    v, {"shot_id": "T20", "template": "NumberCard2",
        "props": {"claim": "C12",
                  "value": {"text": "$65,000,000"}}},
    e14_nums, status=e14_status, superseded=e14_sup)
expect("item 2: a props-level claim binds — the "
       "superseded $65,000,000 FAILs exactly as the "
       "element-level placement does",
       n == 1 and len(v.items) == 1
       and "SUPERSEDES" in v.items[0], "; ".join(v.items))

v = V()
n = vs.check_claim_bindings(
    v, {"shot_id": "T21", "template": "NumberCard2",
        "props": {"claim": "C13",
                  "value": {"text": "$41,340,181"}}},
    e11_ledger)
expect("item 2 control: a correct props-level binding "
       "PASSes", n == 1 and not v.items,
       "; ".join(v.items))

# --- Item 3: qualifier binding (E14_33's shape) -------
def e14_33_shot(label_text, cid="C18",
                value_text="$147,000,000"):
    return {"shot_id": "E14_33", "template": "NumberCard2",
            "props": {
                "value": {"text": value_text,
                          "claim": cid},
                "label": {"text": label_text}}}


v = V()
vs.check_claim_bindings(
    v, e14_33_shot("TOTAL ISSUED TO JULY 15, 1893"),
    e14_nums, status=e14_status, superseded=e14_sup,
    qualifiers=e14_q)
expect("item 3: a bare exact count of C18's 'more "
       "than $147,000,000' FAILs naming the missing "
       "qualifier's screen form",
       len(v.items) == 1 and "bound" in v.items[0]
       and "OVER" in v.items[0], "; ".join(v.items))

v = V()
vs.check_claim_bindings(
    v, e14_33_shot("OR MORE BY JULY 15, 1893"),
    e14_nums, status=e14_status, superseded=e14_sup,
    qualifiers=e14_q)
expect("item 3 strictness: 'OR MORE' WEAKENS a "
       "more-than bound (it admits the equality the "
       "bound excludes) and FAILs like a missing "
       "qualifier", len(v.items) == 1,
       "; ".join(v.items))

v = V()
vs.check_claim_bindings(
    v, e14_33_shot("OVER $147,000,000 BY JULY 15, 1893"),
    e14_nums, status=e14_status, superseded=e14_sup,
    qualifiers=e14_q)
expect("item 3: the strict screen form OVER PASSes",
       not v.items, "; ".join(v.items))

v = V()
vs.check_claim_bindings(
    v, {"shot_id": "T22", "template": "NumberCard2",
        "props": {"value": {"text": "158",
                            "claim": "C19"},
                  "label": {"text": "BANKS SUSPENDED"}}},
    e14_nums, status=e14_status, superseded=e14_sup,
    qualifiers=e14_q)
expect("item 3 control: an unqualified row (C19) "
       "binds with a plain label — no qualifier is "
       "demanded of it", not v.items, "; ".join(v.items))

# Designated mode: the qualifier rides the claim_value
# cell itself.
QUAL_LEDGER = (
    "claim_id,claim,source,status,claim_value\n"
    "C60,\"Total issued to July 15 1893 was more than "
    "$147,000,000\",fixture,verified,"
    "\"more than $147,000,000\"\n")
with tempfile.TemporaryDirectory() as td:
    p = Path(td) / "qual.csv"
    p.write_text(QUAL_LEDGER)
    (q_nums, _qd, q_des, q_status, q_sup,
     q_q) = vs.load_claim_ledger_full(p)
expect("item 3: a qualified claim_value cell still "
       "designates its one number (as a one-value set "
       "— the designated map's value-set shape)",
       q_des == {"C60": {147000000.0}}, str(q_des))
v = V()
vs.check_claim_bindings(
    v, e14_33_shot("TOTAL ISSUED", cid="C60"), q_nums,
    designated=q_des, status=q_status, superseded=q_sup,
    episode_num=15, qualifiers=q_q)
expect("item 3 designated mode: a bare count of a "
       "qualified designated value FAILs",
       len(v.items) == 1 and "bound" in v.items[0],
       "; ".join(v.items))
v = V()
vs.check_claim_bindings(
    v, e14_33_shot("MORE THAN $147,000,000 ISSUED",
                   cid="C60"), q_nums,
    designated=q_des, status=q_status, superseded=q_sup,
    episode_num=15, qualifiers=q_q)
expect("item 3 designated mode: MORE THAN on screen "
       "PASSes", not v.items, "; ".join(v.items))

# --- Item 5: the status allowlist ----------------------
STATUS_LEDGER = (
    "claim_id,claim,source,status\n"
    "C70,\"The reserve was $10,000,000\",fixture,"
    "superseded\n"
    "C71,\"The reserve was $10,000,000\",fixture,"
    "banana\n"
    "C72,\"The reserve was $10,000,000\",fixture,"
    "verified\n")
with tempfile.TemporaryDirectory() as td:
    p = Path(td) / "status.csv"
    p.write_text(STATUS_LEDGER)
    (s_nums, _sd, _sdes, s_status, s_sup,
     _sq) = vs.load_claim_ledger_full(p)
for cid, word in (("C70", "superseded"),
                  ("C71", "banana")):
    v = V()
    vs.check_claim_bindings(
        v, one_shot({"value": 10000000, "claim": cid}),
        s_nums, status=s_status, superseded=s_sup)
    expect(f"item 5: a row recorded {word!r} refuses "
           f"by name (the allowlist refuses what the "
           f"deny-list never named)",
           len(v.items) == 1 and word in v.items[0],
           "; ".join(v.items))
v = V()
vs.check_claim_bindings(
    v, one_shot({"value": 10000000, "claim": "C72"}),
    s_nums, status=s_status, superseded=s_sup)
expect("item 5 control: a verified row binds",
       not v.items, "; ".join(v.items))

# On E12's REAL ledger: exactly the rows whose status
# head stands may bind a value the row states; every
# other row (press-only, secondary, unresolved, in
# their annotated recorded forms) refuses.
(e12_nums, _d2, _des2, e12_status,
 e12_sup, _q2) = vs.load_claim_ledger_full(
    ROOT / "docs/ledger/task/e12-jekyll-island/"
    "claim-ledger.csv")
bad = []
for cid, nums in e12_nums.items():
    if not nums:
        continue
    v = V()
    vs.check_claim_bindings(
        v, one_shot({"value": nums[0], "claim": cid}),
        e12_nums, status=e12_status, superseded=e12_sup)
    head = vs._status_head(e12_status.get(cid, ""))
    if head in vs._CLAIM_BINDABLE_STATUS_HEADS:
        if v.items:
            bad.append((cid, "standing row refused",
                        v.items))
    elif not v.items:
        bad.append((cid, "non-standing row bound",
                    e12_status.get(cid)))
expect("item 5: on E12's real ledger, exactly the "
       "standing-status rows bind (verified incl. its "
       "annotated forms); press-only / secondary / "
       "unresolved refuse", not bad, str(bad)[:300])

# --- Verification round 2, item 6: scale/unit-blind
# binding. The old matcher tried every power-of-1000
# scale, so $41.3B, 41.3% and $41,340 all 'bound' to
# the $41,340,181 row. The display now binds only at
# the scale its own valueText declares.
for bad_el, word in (
        ({"value": 41.3, "valueText": "$41.3B",
          "claim": "C13"}, "$41.3B"),
        ({"value": 41.3, "valueText": "41.3%",
          "claim": "C13"}, "41.3%"),
        ({"value": 41340, "valueText": "$41,340",
          "claim": "C13"}, "$41,340"),
        ({"value": 41.3, "claim": "C13"}, "bare 41.3")):
    v = V()
    vs.check_claim_bindings(v, one_shot(bad_el), e11_ledger)
    expect(f"item 6: {word} refuses the $41,340,181 row "
           f"(scale/unit-blind binding closed)",
           len(v.items) == 1, "; ".join(v.items))

SCALE_LEDGER = (
    "claim_id,claim,source,status\n"
    "C80,\"The February 1895 issue was $97,030,000\","
    "fixture,verified\n")
with tempfile.TemporaryDirectory() as td:
    p = Path(td) / "scale.csv"
    p.write_text(SCALE_LEDGER)
    sc_nums, _scd = vs.load_claim_ledger(p)
v = V()
vs.check_claim_bindings(
    v, one_shot({"value": 97.0, "valueText": "$97.0M",
                 "claim": "C80"}), sc_nums)
expect("item 6 control: $97.0M binds its $97,030,000 "
       "row (a rounding at coarser precision, same unit "
       "and magnitude)", not v.items, "; ".join(v.items))

# --- Verification round 2, item 7: coverage/binding
# element shapes. PhotoCard title/subline figures,
# count milestones and timeline money milestones are
# figure elements; a milestone's figure binds through
# its label; dates in credits and folio numbers are
# not figures.
def cov_shot(props):
    return {"shot_id": "T9", "template": "TimelineChart2",
            "props": props}


v = V()
n_un = vs.check_claim_coverage(v, cov_shot(
    {"card": {"title": "THE RESERVE: $41,340,181",
              "subline": "FEBRUARY 1895"}}))
expect("item 7: a PhotoCard title figure is a coverage "
       "element (flagged INCOMPLETE unbound)",
       n_un == 1 and len(v.incomplete) == 1,
       "; ".join(v.incomplete))

v = V()
n_un = vs.check_claim_coverage(v, cov_shot(
    {"milestones": [{"label": "503 BANKS SUSPENDED"}]}))
expect("item 7: a count milestone is a coverage element",
       n_un == 1 and len(v.incomplete) == 1,
       "; ".join(v.incomplete))

v = V()
n_un = vs.check_claim_coverage(v, cov_shot(
    {"milestones": [{"label": "$74.1M · JAN 1894"}]}))
expect("item 7: a timeline money milestone is a "
       "coverage element", n_un == 1
       and len(v.incomplete) == 1, "; ".join(v.incomplete))

v = V()
n_un = vs.check_claim_coverage(v, cov_shot(
    {"credits": [{"credit": "Annual Report 1893, "
                            "p. 47"}],
     "milestones": [{"label": "1893"},
                    {"label": "JAN 1894"},
                    {"label": "p. 47"}]}))
expect("item 7 control: dates inside credits, bare "
       "years and folio numbers are NOT figures",
       n_un == 0 and not v.incomplete,
       "; ".join(v.incomplete))

# A milestone carrying a claim id binds through its
# label's figure (it 'can't bind at all' before).
v = V()
vs.check_claim_bindings(v, cov_shot(
    {"milestones": [{"label": "$41.3M · FEB 1895",
                     "claim": "C13"}]}), e11_ledger)
expect("item 7: a timeline milestone binds its claim "
       "through its label figure ($41.3M ↔ $41,340,181)",
       not v.items, "; ".join(v.items))

v = V()
vs.check_claim_bindings(v, cov_shot(
    {"milestones": [{"label": "$41.3B · FEB 1895",
                     "claim": "C13"}]}), e11_ledger)
expect("item 7 + 6: the same milestone at $41.3B "
       "refuses", len(v.items) == 1, "; ".join(v.items))

# ============================================================
# DESIGNATED-MODE VALUE SETS — a row designates a SET of
# values (the claim_value column lists them ';'-separated),
# and a column-less ledger designates through a SIDECAR
# whose every form must appear verbatim in its row's own
# standing claim text (the E15 bridge: E15's sealed ledger
# carries no claim_value column, so designated mode could
# not run on it at all — the Gate 4 blocker this closes).
# ============================================================

SET_LEDGER = (
    "claim_id,claim,source,status,claim_value\n"
    "C02,\"Bank suspensions: 1,350 in 1930; 2,293 in "
    "1931; 1,453 in 1932\",fixture,confirmed,"
    "\"1,350; 2,293; 1,453\"\n")
with tempfile.TemporaryDirectory() as td:
    p = Path(td) / "set.csv"
    p.write_text(SET_LEDGER)
    (set_nums, _sd2, set_des, set_status,
     set_sup, set_q) = vs.load_claim_ledger_full(p)
expect("value sets: a ';'-separated claim_value cell "
       "designates the row's whole set",
       set_des == {"C02": {1350.0, 2293.0, 1453.0}},
       str(set_des))
for val in (1350, 2293, 1453):
    v = V()
    vs.check_claim_bindings(
        v, one_shot({"value": val, "claim": "C02"}),
        set_nums, designated=set_des, status=set_status,
        superseded=set_sup, episode_num=15)
    expect(f"value sets: designated member {val} PASSes",
           not v.items, "; ".join(v.items))
v = V()
vs.check_claim_bindings(
    v, one_shot({"value": 1930, "claim": "C02"}), set_nums,
    designated=set_des, status=set_status,
    superseded=set_sup, episode_num=15)
expect("value sets: 1930 FAILs — the row's text states "
       "it (a year) but the row does not DESIGNATE it",
       len(v.items) == 1 and "designates" in v.items[0],
       "; ".join(v.items))
v = V()
vs.check_claim_bindings(
    v, one_shot({"value": 2294, "claim": "C02"}), set_nums,
    designated=set_des, status=set_status,
    superseded=set_sup, episode_num=15)
expect("value sets: a one-digit alteration (2,294) "
       "FAILs", len(v.items) == 1, "; ".join(v.items))
for bad_cell in ("1,350; soon", "the big one"):
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "bad.csv"
        p.write_text(
            "claim_id,claim,source,status,claim_value\n"
            "C02,\"Bank suspensions: 1,350 in 1930\","
            f"fixture,confirmed,\"{bad_cell}\"\n")
        try:
            vs.load_claim_ledger_full(p)
            raised = False
        except ValueError:
            raised = True
    expect(f"value sets: claim_value {bad_cell!r} is "
           f"misshapen and fails closed", raised)

# --- The sidecar (a column-less ledger's bridge) ------
SIDECAR_LEDGER = (
    "claim_id,claim,source,status\n"
    "C02,\"Bank suspensions: 1,350 in 1930; 2,293 in "
    "1931; 1,453 in 1932\",fixture,confirmed\n"
    "C09,\"The reserve held 250 banks' paper\",fixture,"
    "verified\n"
    "C10,\"Old telling says the count was 99 - "
    "CORRECTED: the count was 42\",fixture,corrected\n")


def load_sidecar(td, sidecar_obj, ledger_text=SIDECAR_LEDGER):
    lp = Path(td) / "ledger.csv"
    lp.write_text(ledger_text)
    sp = Path(td) / "designations.json"
    sp.write_text(json.dumps(sidecar_obj))
    return vs.load_claim_designations(lp, sp)


with tempfile.TemporaryDirectory() as td:
    sc_des = load_sidecar(td, {"C02": ["1,350", "2,293",
                                        "1,453"]})
expect("sidecar: the map covers every row — named rows "
       "carry their set, unnamed rows designate nothing",
       sc_des == {"C02": {1350.0, 2293.0, 1453.0},
                  "C09": None, "C10": None}, str(sc_des))
with tempfile.TemporaryDirectory() as td:
    lp = Path(td) / "ledger.csv"
    lp.write_text(SIDECAR_LEDGER)
    (sc_nums, _sd3, sc_none, sc_status,
     sc_sup, sc_q) = vs.load_claim_ledger_full(lp)
expect("sidecar: the fixture ledger itself is "
       "column-less (its parse designates None)",
       sc_none is None)
v = V()
vs.check_claim_bindings(
    v, one_shot({"value": 2293, "claim": "C02"}), sc_nums,
    designated=sc_des, status=sc_status,
    superseded=sc_sup, episode_num=15)
expect("sidecar: a designated member PASSes through "
       "the sidecar map", not v.items, "; ".join(v.items))
v = V()
vs.check_claim_bindings(
    v, one_shot({"value": 12, "claim": "C09"}), sc_nums,
    designated=sc_des, status=sc_status,
    superseded=sc_sup, episode_num=15)
expect("sidecar: a row the sidecar does not name "
       "refuses its bindings (an empty cell's verdict)",
       len(v.items) == 1
       and "no designated claim_value" in v.items[0],
       "; ".join(v.items))

for name, obj in (
        ("a form the row never states ('9,999')",
         {"C02": ["9,999"]}),
        ("an unknown claim id", {"C77": ["5"]}),
        ("a fragment of a larger figure ('25' inside "
         "the row's '250')", {"C09": ["25"]}),
        ("a corrected row's BRIEF-half value ('99' — "
         "the half the correction replaces)",
         {"C10": ["99"]}),
        ("an empty forms list", {"C02": []}),
        ("a non-list forms value", {"C02": "1,350"})):
    with tempfile.TemporaryDirectory() as td:
        try:
            load_sidecar(td, obj)
            raised = False
        except ValueError:
            raised = True
    expect(f"sidecar: {name} fails closed", raised)
with tempfile.TemporaryDirectory() as td:
    ok_des = load_sidecar(td, {"C10": ["42"]})
expect("sidecar control: a corrected row's STANDING-"
       "half value ('42') designates clean",
       ok_des["C10"] == {42.0}, str(ok_des))
with tempfile.TemporaryDirectory() as td:
    try:
        load_sidecar(td, {"C01": ["4500000"]},
                     ledger_text=DESIGNATED_LEDGER)
        raised = False
    except ValueError:
        raised = True
expect("sidecar: a ledger that already carries the "
       "claim_value column refuses a sidecar (two "
       "designation sources are a conflict)", raised)

# --- E15's REAL packet (fixtures: the sealed ledger
# byte-for-byte, its sidecar, its bound shots) ---------
(e15_nums, _ed, e15_col_des, e15_status,
 e15_sup, e15_q) = vs.load_claim_ledger_full(
    HERE / "claim_binding_fixtures" / "e15-claim-ledger.csv")
expect("E15: the sealed ledger carries no claim_value "
       "column (the bridge's premise)",
       e15_col_des is None)
e15_des = vs.load_claim_designations(
    HERE / "claim_binding_fixtures" / "e15-claim-ledger.csv",
    HERE / "claim_binding_fixtures"
    / "e15-claim-designations.json")
expect("E15: the sidecar designates C02's three "
       "suspension counts and C22's three reopening "
       "counts from the rows' own words",
       e15_des["C02"] == {1350.0, 2293.0, 1453.0}
       and e15_des["C22"] == {5387.0, 7350.0, 12737.0},
       str({k: e15_des[k] for k in ("C02", "C22")}))
e15_shots = json.loads(
    (HERE / "claim_binding_fixtures"
     / "e15-bound-shots.json").read_text())["shots"]
v = V()
total = 0
for s in e15_shots:
    total += vs.check_claim_bindings(
        v, s, e15_nums, designated=e15_des,
        status=e15_status, superseded=e15_sup,
        episode_num=15, qualifiers=e15_q)
expect("E15: every bound element of the real shotlist "
       "verifies against the sidecar designations "
       "(qualifier bindings included)",
       total == 20 and not v.items, "; ".join(v.items))
v = V()
total = 0
for s in e15_shots:
    total += vs.check_claim_bindings(
        v, s, e15_nums, designated=None,
        status=e15_status, superseded=e15_sup,
        episode_num=15, qualifiers=e15_q)
expect("E15 control: with NO designation source the "
       "same elements are counted but not value-checked "
       "(the caller's INCOMPLETE is the verdict — the "
       "blocker this fix removes)",
       total == 20 and not v.items, "; ".join(v.items))
planted = json.loads(json.dumps(e15_shots))
for s in planted:
    if s["shot_id"] == "E15_47":
        for m in s["props"]["chart"]["milestones"]:
            if m.get("value") == 2293:
                m["value"] = 2294
                m["valueText"] = "2,294"
                m["label"] = "2,294 SUSPENDED · 1931"
v = V()
for s in planted:
    vs.check_claim_bindings(
        v, s, e15_nums, designated=e15_des,
        status=e15_status, superseded=e15_sup,
        episode_num=15, qualifiers=e15_q)
expect("E15: the planted 2,294 on S47 FAILs naming C02",
       len(v.items) == 1 and "C02" in v.items[0]
       and "2,294" in v.items[0], "; ".join(v.items))

# --- End-to-end: the validator CLI on an episode-15
# packet shape — no sidecar is the blocker (INCOMPLETE),
# the sidecar runs the check (PASS), an altered value
# FAILs through the CLI. -------------------------------
def run_validator_desig(td, shotlist, with_sidecar):
    (td / "cues.json").write_text(json.dumps(
        {"spans": [{"id": "C01", "span_start": 0.0,
                    "span_end": 8.0}]}))
    p = td / "shotlist.json"
    p.write_text(json.dumps(shotlist))
    cmd = [sys.executable, str(HERE / "validate_shotlist.py"),
           "--shotlist", str(p), "--pool",
           str(td / "pool.json"), "--cues",
           str(td / "cues.json"), "--assets-dir",
           str(td / "assets"), "--narration",
           str(td / "narr.txt"), "--claims",
           str(td / "claim-ledger.csv"), "--banned",
           str(td / "banned-claims.json")]
    if with_sidecar:
        cmd += ["--claim-designations",
                str(td / "claim-designations.json")]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def desig_shotlist(value_text):
    return {"episode": "e15-fixture", "shots": [{
        "shot_id": "E15_01", "template": "NumberCard2",
        "start": 0.0, "end": 8.0, "duration_s": 8.0,
        "narration": {"cue_id": "C01"}, "asset_id": "A1",
        "asset": {"file": "a1.jpg"},
        "props": {
            "source": "Fixture · Public record",
            "focal": {"x": 0.5, "y": 0.4},
            "value": {"text": value_text, "claim": "C02",
                      "reveal": [0.3, 0.9], "out": 8},
            "label": {"text": "BANKS SUSPENDED IN 1931",
                      "reveal": [1.0, 1.6], "out": 8}}}]}


with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    (td / "assets").mkdir()
    from PIL import Image as _Image
    _Image.new("RGB", (100, 100), (90, 80, 70)).save(
        td / "assets" / "a1.jpg")
    pool = {"assets": {"A1": {
        "file": "a1.jpg", "verdict": "PASS",
        "license": "Public domain",
        "narration_line": "fixture",
        "credit": "Public domain"}}}
    (td / "pool.json").write_text(json.dumps(pool))
    (td / "narr.txt").write_text("fixture\n")
    (td / "claim-ledger.csv").write_text(SIDECAR_LEDGER)
    (td / "claim-designations.json").write_text(
        json.dumps({"C02": ["1,350", "2,293", "1,453"]}))
    (td / "banned-claims.json").write_text(json.dumps(
        {"patterns": [{"id": "B1", "match":
                       "a phrase that never appears"}]}))

    rc, out = run_validator_desig(
        td, desig_shotlist("2,293"), with_sidecar=False)
    expect("end-to-end: an episode-15 packet whose "
           "ledger designates through NEITHER source is "
           "INCOMPLETE (the Gate 4 blocker, reproduced)",
           rc != 0 and "cannot run in designated mode"
           in out, out[-400:])
    rc, out = run_validator_desig(
        td, desig_shotlist("2,293"), with_sidecar=True)
    expect("end-to-end: with the sidecar the designated "
           "check RUNS and the packet PASSes",
           rc == 0 and "VALIDATOR PASS" in out, out[-400:])
    rc, out = run_validator_desig(
        td, desig_shotlist("2,294"), with_sidecar=True)
    expect("end-to-end: with the sidecar an altered "
           "displayed value FAILs naming the claim",
           rc != 0 and "C02" in out
           and "designates" in out, out[-400:])

print()
if FAILURES:
    print(f"{len(FAILURES)} expectation(s) FAILED")
    sys.exit(1)
print("all claim-binding expectations hold")
