#!/usr/bin/env python3
"""Negative tests for fix round 2 (library v2.9) — the validator
and measurer items of the harvest-7 consolidated scope
(runtime/red-team/fix-round-2-scope.md, Tier 1 + item 19).

Fixtures: tools/redteam_fixtures/harvest7/fix2/ — the auditors'
own bundle fixtures (audit #5, rt-shotlist-band + rt-harvest),
copied verbatim, plus measured-block variants built in temp
dirs by the current measure_text_block.

Cases:
  item 1 (B-F3)  f3a correct crop-space band PASSES; f3b
                 full-image band on a cropped page FAILS.
  item 8 (B-F1)  f1 with the auditors' static pool passes only
                 as a legacy record (no line data); f1 with a
                 block measured by the current tool FAILS —
                 the margin is capped at half a line pitch.
  item 7 (B-F2)  f2 text_block copied from the band over a
                 blank region FAILS (the block covers no ink);
                 a text_block whose recorded source hash does
                 not match the bound asset FAILS.
  item 6 (B-F5)  f5a docAspect 2.0 on a 0.75 page FAILS;
                 f5b docAspect "6" (string) FAILS by name.
  item 2 (A-F1)  fidelity numbers compare by value: the
                 a3_battery NUM mismatches fail; value-equal
                 forms (1300 vs "one thousand three hundred")
                 still pass. Post-round-2 residual: a bare
                 digit takes cardinal readings only — 13 vs
                 "thirteenth" FAILS both directions; "13th"
                 vs "thirteenth" still passes.
  item 3 (F1/A-F2) the chiastic opposite clause fails the
                 anchor check; a quote dropping its sentence's
                 negation fails; the divergence message quotes
                 the shot's OWN cue.
  item 4 (A-F4/A-F5) a cue without "text" is a violation,
                 never a silent skip; --narration binds the
                 cue texts to the sealed narration (a
                 co-mutated cue fails).
  item 19 (D-4)  F27 binding: one-word and zero-word audited
                 lines FAIL on episode data; the min()
                 relaxation survives only for pools marked
                 synthetic (the edge grid's fixtures).
  item 8 (B-F4/B-F6/#10) the measurer: a --region ending
                 exactly at ink reports region_edge_ink; the
                 widow line is inside the measured block;
                 speckle no longer widens the block to the
                 whole page; a scan border is not the block.

Run: python3 tools/fix2_validator_negative_tests.py
"""
import copy
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIX = HERE / "redteam_fixtures" / "harvest7" / "fix2"
VALIDATOR = HERE / "validate_shotlist.py"
sys.path.insert(0, str(HERE))
import measure_text_block as mtb  # noqa: E402
import validate_shotlist as vs  # noqa: E402

FAILS = []


def expect(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name
          + (f" — {detail}" if detail and not cond else ""))
    if not cond:
        FAILS.append(name)


def _auto_narration(cues_path):
    """v2.11 (CE-2): a narration file built from the case's
    own cue texts, so the validator's narration binding
    (F-31: no PASS without --narration) runs without
    becoming the variable under test. Cases that test the
    binding itself pass their own --narration via extra."""
    spans = json.loads(Path(cues_path).read_text()).get("spans", [])
    lines = [s.get("text", "") for s in spans if s.get("text")]
    fd, name = tempfile.mkstemp(prefix="narr-", suffix=".txt")
    with os.fdopen(fd, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    return name


def run_validate(shotlist, pool, cues, assets=None, extra=()):
    cmd = [sys.executable, str(VALIDATOR), "--shotlist", str(shotlist),
           "--pool", str(pool), "--cues", str(cues)]
    if assets is not None:
        cmd += ["--assets-dir", str(assets)]
    if "--narration" not in extra:
        cmd += ["--narration", _auto_narration(cues)]
    cmd += list(extra)
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def fixture(name):
    d = FIX / name
    return d / "s.json", d / "p.json", d / "c.json"


def with_provenance(pool_path, tmp):
    """A temp copy of a fixture pool whose A1 text_block
    records the true source hash of the bound asset.

    v2.10 (harvest-8 M1): the auditors' bundle pools carry
    bare-geometry blocks with no source_sha256; under the
    A4 rule such a run is INCOMPLETE (provenance not
    verified), never the v2.9 silent PASS these cases were
    written against. The cases below pin GEOMETRY (crop
    space, legacy margins), so the block is given its honest
    provenance and nothing else changes — the validator is
    not weakened to accommodate the fixture (the L418
    pattern).

    v2.11 (CE-3, F-33): the same pattern for the region
    key — the measurer always records it, and a block with
    NO region key is INCOMPLETE under F-33. v2.11 Batch 4
    (CE-B4-2, Class G): the 2.11 measurer records the whole
    image as [0.0, 0.0, 1.0, 1.0] (a null region is a
    pre-2.11 record whose frame-edge status was never
    derived and now records INCOMPLETE); these fixture
    pages are uncropped, so the temp copy records the
    current whole-image shape."""
    import hashlib
    pool = json.loads(Path(pool_path).read_text())
    pool["assets"]["A1"]["text_block"]["source_sha256"] = \
        hashlib.sha256((ASSETS / "doc.png").read_bytes()).hexdigest()
    pool["assets"]["A1"]["text_block"]["region"] = \
        [0.0, 0.0, 1.0, 1.0]
    out = Path(tmp) / "p.json"
    out.write_text(json.dumps(pool))
    return out


ASSETS = FIX / "assets"

# v2.11 Batch 8 (CE-B8-1): the band cases below convert
# to the Class I regime — the pool block becomes the
# current whole-page measurement of the bound page and
# the shot names its passage (recovered from the
# fixture's original block against the measured
# inventory) with the derived record attached. The
# properties under test (crop space, provenance,
# line-cutting) are re-planted in their Class I shapes
# at each case.
MEASURED = mtb.measure(ASSETS / "doc.png")


def class_i_packet(fixture_name, tmp, tb=None,
                   shift_record=None):
    """(shotlist, pool, cues) paths for a banded fixture
    converted to Class I: pool A1 block = tb (default the
    honest measurement); the shot's band/bandWindow are
    deleted, its passage recovered from the fixture's
    ORIGINAL block, its record derived (optionally
    shifted, for the line-cutting plant)."""
    tmp = Path(tmp)
    s_p, p_p, c_p = fixture(fixture_name)
    orig = json.loads(p_p.read_text())["assets"]["A1"][
        "text_block"]
    pool = json.loads(p_p.read_text())
    pool["assets"]["A1"]["text_block"] = (
        tb if tb is not None else MEASURED)
    (tmp / "p.json").write_text(json.dumps(pool))
    shotlist = json.loads(s_p.read_text())
    props = shotlist["shots"][0]["props"]
    rows = [i for i, b in enumerate(MEASURED["line_boxes"])
            if min(b[3], orig["y1"]) - max(b[1], orig["y0"])
            >= 0.4 * (b[3] - b[1])]
    props.pop("band", None)
    props.pop("bandWindow", None)
    props["passage"] = {"lines": [rows[0], rows[-1]]}
    rec = mtb.derive_band(ASSETS / "doc.png", MEASURED,
                          {"lines": [rows[0], rows[-1]]},
                          view=props.get("crop"))
    if shift_record:
        rec = json.loads(json.dumps(rec))
        for ln in rec["lines"]:
            ln[1] += shift_record
            ln[3] += shift_record
        rec["rect"][1] += shift_record
        rec["rect"][3] += shift_record
    props["band_derived"] = rec
    (tmp / "s.json").write_text(json.dumps(shotlist))
    return tmp / "s.json", tmp / "p.json", c_p


# --- item 1: band-fit coordinate space (B-F3) ----------------
# Class I shape: a correct passage on a cropped page
# passes (the derivation runs in the crop's view); an
# authored band rectangle — in ANY coordinate space —
# is rejected as a deleted key.
with tempfile.TemporaryDirectory() as td:
    rc, out = run_validate(*class_i_packet(
        "f3a_crop_correct_band", td), ASSETS)
    expect("fix2 B-F3 f3a: correct passage on cropped "
           "page passes (CE-B8-1)", rc == 0, out[:300])
rc, out = run_validate(*fixture("f3b_crop_fullimage_band"), ASSETS)
expect("fix2 B-F3 f3b: authored band on cropped page "
       "rejected (CE-B8-1)",
       rc == 1 and "props.band is deleted" in out, out[:300])
with tempfile.TemporaryDirectory() as td:
    rc, out = run_validate(*class_i_packet("d_ok", td),
                           ASSETS)
    expect("fix2 B-F3 d_ok control still passes", rc == 0,
           out[:300])

# --- item 8: margin in line units (B-F1) ---------------------
# Class I shapes (CE-B8-1): a legacy pool's authored band
# is refused outright (the deleted key — pool line data
# no longer decides anything); a derived record shifted
# to cut the passage's lines fails re-derivation.
with tempfile.TemporaryDirectory() as td:
    s_p, p_p, c_p = fixture("f1_slice_lines")
    rc, out = run_validate(s_p, with_provenance(p_p, td), c_p,
                           ASSETS)
    expect("fix2 B-F1 f1 legacy authored band refused "
           "(CE-B8-1)",
           rc == 1 and "props.band is deleted" in out,
           out[:300])
measured = MEASURED
with tempfile.TemporaryDirectory() as td:
    rc, out = run_validate(*class_i_packet(
        "f1_slice_lines", td,
        shift_record=MEASURED["line_pitch"] / 2), ASSETS)
expect("fix2 B-F1 f1 derived record shifted to cut lines "
       "fails (CE-B8-1)",
       rc == 1 and "props.band_derived does not match "
       "the derivation" in out, out[:300])
expect("fix2 B-F1 measured block carries line data",
       measured.get("lines", 0) >= 2
       and 0 < measured.get("line_pitch", 0) < 0.05,
       str(measured))

# --- item 7: text_block provenance + content (B-F2) ----------
# Class I shapes (CE-B8-1): the f2 plant (an authored
# rectangle over an inkless region, grounded on a bare
# copied block) is refused as an authored band — under
# Class I an inkless region has no lines to name, so the
# failure moved to authoring, by design. The provenance
# pair converts: only the pool block's recorded hash
# differs between the two runs.
rc, out = run_validate(*fixture("f2_unbound_textblock"), ASSETS)
expect("fix2 B-F2 f2: authored band over blank region "
       "refused (CE-B8-1)",
       rc == 1 and "props.band is deleted" in out, out[:300])
with tempfile.TemporaryDirectory() as td:
    tb = dict(MEASURED)
    tb["source_sha256"] = "0" * 64
    rc, out = run_validate(*class_i_packet("d_ok", td,
                                           tb=tb), ASSETS)
    expect("fix2 B-F2 provenance hash mismatch fails",
           rc == 1 and "provenance" in out, out[:300])
with tempfile.TemporaryDirectory() as td:
    rc, out = run_validate(*class_i_packet("d_ok", td),
                           ASSETS)
    expect("fix2 B-F2 honest measured block with provenance passes",
           rc == 0, out[:300])

# --- item 6: docAspect verified (B-F5) -----------------------
rc, out = run_validate(*fixture("f5a_docaspect_2_0"), ASSETS)
expect("fix2 B-F5 f5a: docAspect 2.0 on a 0.75 page fails",
       rc == 1 and "docAspect" in out, out[:300])
rc, out = run_validate(*fixture("f5b_docaspect_str6"), ASSETS)
expect("fix2 B-F5 f5b: string docAspect fails by name",
       rc == 1 and "docAspect" in out, out[:300])

# --- items 2/3/4: fidelity -----------------------------------
def fidelity(shots, cues):
    v = vs.Violations()
    stats = vs.check_text_fidelity(v, shots, cues, {})
    return list(v.items), stats


def stmt_shot(text, start=0.0, end=5.0, cue="C1"):
    return {"shot_id": "S1", "start": start, "end": end,
            "template": "KineticStatement",
            "narration": {"cue_id": cue},
            "props": {"statement": {"text": text}}}


def quote_shot(text, start=0.0, end=5.0, cue="C1"):
    return {"shot_id": "S1", "start": start, "end": end,
            "template": "QuoteCard",
            "narration": {"cue_id": cue},
            "props": {"quote": {"text": text}}}


def cue(text, start=0.0, end=5.0, cid="C1"):
    return {cid: {"id": cid, "text": text,
                  "span_start": start, "span_end": end}}


NUM_FAILS = [
    ("nearer three million dollars", "nearer 300 million dollars"),
    ("nearer three million dollars", "nearer 1300 million dollars"),
    ("twenty brokers signed", "21 brokers signed"),
    ("one bank failed", "1000 bank failed"),
    ("Eight weeks later", "800 weeks later"),
    ("seven brokers signed", "1792 brokers signed"),
    ("In 1792, it fell.", "In seven, it fell."),
    ("In 1792, it fell.", "In second, it fell."),
    ("On March 22, he wrote.", "On March second, he wrote."),
    ("Twenty banks held the gold.", "21 banks held the gold."),
    ("One hundred bars were moved.", "101 bars were moved."),
    # post-round-2 residual: cardinal != ordinal — a bare
    # digit must not align with an ordinal word, either way.
    ("the 13 banks", "the thirteenth banks"),
    ("the thirteenth banks", "the 13 banks"),
]
for locked, shown in NUM_FAILS:
    items, _ = fidelity([stmt_shot(shown)], cue(locked))
    expect(f"fix2 A-F1 number by value: {shown!r} vs {locked!r}",
           len(items) > 0, str(items)[:160])

NUM_PASSES = [
    ("one thousand three hundred brokers signed",
     "1300 brokers signed"),
    ("three hundred men marched", "300 men marched"),
    ("In 1792, it fell.", "In seventeen ninety-two, it fell."),
    # cardinal readings of a bare digit, and the ordinal
    # equivalence where the digit itself is ordinal-marked.
    ("the 13 banks", "the thirteen banks"),
    ("the thirteen banks", "the 13 banks"),
    ("the 13th bank", "the thirteenth bank"),
    ("the thirteenth bank", "the 13th bank"),
]
for locked, shown in NUM_PASSES:
    items, _ = fidelity([stmt_shot(shown)], cue(locked))
    expect(f"fix2 A-F1 value-equal form passes: {shown!r}",
           items == [], str(items)[:160])

# chiastic cue: the statement shows the opposite clause
CHIA = ("The city panicked and the banks failed, then the banks "
        "panicked and the city failed")
items, _ = fidelity(
    [stmt_shot("the banks panicked and the city failed",
               start=0.0, end=5.0)],
    cue(CHIA, 0.0, 10.0))
expect("fix2 F1 chiastic opposite clause fails (anchor)",
       len(items) > 0, str(items)[:160])
items, _ = fidelity(
    [stmt_shot("the banks panicked and the city failed",
               start=5.0, end=10.0)],
    cue(CHIA, 0.0, 10.0))
expect("fix2 F1 second clause in its own half passes",
       items == [], str(items)[:160])

# quote dropping its sentence's negation
items, _ = fidelity(
    [quote_shot("one American bank failed.")],
    cue("The banks walked away clean: not one American bank "
        "failed."))
expect("fix2 A-F2 quote dropping negation fails",
       len(items) > 0, str(items)[:160])
items, _ = fidelity(
    [quote_shot("not one American bank failed.")],
    cue("The banks walked away clean: not one American bank "
        "failed."))
expect("fix2 A-F2 quote keeping negation passes",
       items == [], str(items)[:160])

# X7-A3 narrowing (v2.12): a negation in ANOTHER clause of
# the sentence does not govern the quote — the E10
# "administrative problems" shape, adjudicated a checker
# false positive in the 2026-12-02 verification round (the
# "not" belongs to the main clause; the quote sits in a
# subordinate reason phrase the comma closes).
items, _ = fidelity(
    [quote_shot("administrative problems")],
    cue("The Treasury said that, because of \"administrative "
        "problems,\" it could not meet the call within "
        "twenty-four hours."))
expect("fix2 A-F2 other-clause negation passes (X7-A3)",
       items == [], str(items)[:160])

# divergence message quotes the shot's OWN cue (audit-4 F10):
# two cues in scope; the shot's own cue is the SECOND one.
cues2 = {
    "C0": {"id": "C0", "text": "Zebra words come first here.",
           "span_start": 0.0, "span_end": 4.0},
    "C1": {"id": "C1", "text": "The bank held the gold.",
           "span_start": 4.0, "span_end": 9.0},
}
shot = stmt_shot("The bank held the silver.", start=4.0, end=9.0)
items, _ = fidelity([shot], cues2)
expect("fix2 F10 divergence message quotes the shot's own cue",
       len(items) > 0 and "gold" in items[0]
       and "Zebra" not in items[0], str(items)[:200])

# cue without text in a TEXTFUL cues file (an episode's
# shape): violation, never a silent skip. (A wholly textless
# cues file is a synthetic fixture — nothing to check
# against anywhere; coverage owns its spans.)
cues3 = {"C1": {"id": "C1", "span_start": 0.0, "span_end": 5.0},
         "C0": {"id": "C0", "text": "An earlier sentence entirely.",
                "span_start": 10.0, "span_end": 15.0}}
items, stats = fidelity([stmt_shot("The bank held the gold.")],
                        cues3)
expect("fix2 A-F5 cue without text is a violation",
       len(items) > 0 and "no 'text'" in items[0], str(items)[:160])

# --narration binding (A-F4): the cue texts must reproduce
# the sealed narration, in order — a cue co-mutated with the
# shot (the A3 reference itself moved) fails against it.
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    sl = {"episode": "rt", "fps": 30, "shots": [{
        "shot_id": "S1", "start": 0, "end": 6, "duration_s": 6,
        "narration": {"cue_id": "C1"}, "template": "KineticStatement",
        "asset_id": "A1", "credit": "Public domain",
        "props": {"focal": {"x": 0.5, "y": 0.5},
                  "statement": {
            "text": "The bank held the gold.",
            "words": [{"text": t, "at": 0.5 + 0.5 * i}
                      for i, t in enumerate(
                          "The bank held the gold.".split())],
            "out": 5.8}}}]}
    (td / "s.json").write_text(json.dumps(sl))
    pool = {"assets": {"A1": {
        "file": "doc.png", "verdict": "PASS",
        "license": "Public domain",
        "narration_line": "The bank held the gold.",
        "credit": "Public domain"}}}
    (td / "p.json").write_text(json.dumps(pool))
    cues = {"spans": [{"id": "C1", "para": "P1",
                       "text": "The bank held the gold.",
                       "span_start": 0, "span_end": 6}]}
    (td / "c.json").write_text(json.dumps(cues))
    (td / "narr.md").write_text("# Episode\n\nThe bank held "
                                "the gold.\n")
    rc, out = run_validate(td / "s.json", td / "p.json",
                           td / "c.json", ASSETS,
                           extra=("--narration", str(td / "narr.md")))
    expect("fix2 A-F4 cues bound to the sealed narration pass",
           rc == 0, out[:300])
    cues["spans"][0]["text"] = "The bank held the silver."
    sl["shots"][0]["props"]["statement"]["text"] = \
        "The bank held the silver."
    (td / "c.json").write_text(json.dumps(cues))
    (td / "s.json").write_text(json.dumps(sl))
    rc, out = run_validate(td / "s.json", td / "p.json",
                           td / "c.json", ASSETS,
                           extra=("--narration", str(td / "narr.md")))
    expect("fix2 A-F4 co-mutated cue+shot fails vs the narration",
           rc == 1 and "narration" in out, out[:300])

# --- item 19: F27 binding threshold (D-4) --------------------
F27 = FIX / "f27relax"
for pool_name, want_fail in (("p_two_word.json", True),
                             ("p_one_word.json", True),
                             ("p_zero_word.json", True)):
    rc, out = run_validate(F27 / "s2.json", F27 / pool_name,
                           F27 / "c.json", F27 / "assets")
    expect(f"fix2 D-4 F27 {pool_name}: binding "
           f"{'fails' if want_fail else 'passes'}",
           ("binding threshold" in out) == want_fail, out[:240])
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    pool = json.loads((F27 / "p_one_word.json").read_text())
    pool["synthetic"] = True
    (td / "p.json").write_text(json.dumps(pool))
    rc, out = run_validate(F27 / "s2.json", td / "p.json",
                           F27 / "c.json", F27 / "assets")
expect("fix2 D-4 F27 relaxation survives for synthetic pools",
       "binding threshold" not in out, out[:240])

# --- item 8: the measurer (B-F4 / B-F6 / audit-3 #10) --------
reg = mtb.measure(ASSETS / "doc.png",
                  region=(0.1795, 0.372, 0.6385, 0.4355))
expect("fix2 B-F4 region ending at ink reports region_edge_ink",
       bool(reg.get("region_edge_ink")), str(reg))
clean = mtb.measure(FIX / "mt" / "speck_30000.png")
expect("fix2 B-F6 heavy speckle does not widen block to full page",
       clean["x0"] > 0.05 and clean["y0"] > 0.2
       and clean["y1"] < 0.6 and clean["x1"] >= 0.65,
       str(clean))
bord = mtb.measure(FIX / "mt" / "border.png")
expect("fix2 B-F6 scan border is not the measured block",
       bord["x1"] - bord["x0"] > 0.3 and bord["x0"] > 0.05,
       str(bord))
# widow line: 10 full lines + 1 short final line (audit-3 #10
# shape, built fresh here so the fixture is self-contained)
from PIL import Image, ImageDraw  # noqa: E402
with tempfile.TemporaryDirectory() as td:
    p = Path(td) / "widow.png"
    im = Image.new("L", (1000, 1400), 255)
    dr = ImageDraw.Draw(im)
    for i in range(10):
        dr.text((100, 100 + i * 56), "The vault was full of nails "
                "and the clerks counted them twice over",
                fill=0)
    dr.text((100, 100 + 10 * 56), "Signed, W. Duer", fill=0)
    im.save(p)
    blk = mtb.measure(p)
    last_line_bottom = (100 + 10 * 56 + 11) / 1400
expect("fix2 #10 widow line inside the measured block",
       blk["y1"] >= last_line_bottom - 0.002, str(blk))

# Round 8 (re-attack 4, item E): a MapShot focal is
# dead data — MapLayer centre-crops (objectFit cover,
# no objectPosition) and layout emits no map focal, so
# a declared non-centre focal claims a framing that
# does not render. It was judged on range alone
# ({0.05, 0.95} passed). Non-centre is now refused;
# centre and absent pass; photo templates unchanged.
class _V8:
    def __init__(self):
        self.items = []

    def add(self, msg, **_kw):
        self.items.append(msg)


_v = _V8()
vs.check_focal_face(_v, "E99_01", "MapShot",
                    {"focal": {"x": 0.05, "y": 0.95}}, {}, None)
expect("round 8: a non-centre MapShot focal is "
       "refused (dead data)", len(_v.items) == 1,
       str(_v.items))
_v = _V8()
vs.check_focal_face(_v, "E99_01", "MapShot",
                    {"focal": {"x": 0.5, "y": 0.5}}, {}, None)
expect("round 8: a centre MapShot focal passes",
       _v.items == [], str(_v.items))
_v = _V8()
vs.check_focal_face(_v, "E99_01", "MapShot", {}, {}, None)
expect("round 8: an absent MapShot focal passes",
       _v.items == [], str(_v.items))
_v = _V8()
vs.check_focal_face(_v, "E99_02", "PhotoCard",
                    {"focal": {"x": 0.05, "y": 0.95}}, {}, None)
expect("round 8 control: PhotoCard focal behaviour "
       "unchanged (no face record, no violation from "
       "this check)", _v.items == [], str(_v.items))

print(f"fix2_validator_negative_tests: "
      f"{'FAIL ' + str(len(FAILS)) if FAILS else 'PASS'}")
sys.exit(1 if FAILS else 0)
