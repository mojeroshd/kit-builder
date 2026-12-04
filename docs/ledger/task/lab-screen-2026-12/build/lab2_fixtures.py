#!/usr/bin/env python3
"""Lab-2 off-specimen fixtures (fix-design v2 A14): mechanism
proofs on data the lab-1 specimen never contained, run
against the lib-2.12 machinery on kit main.

  F-A  UnitGrid2 bound states on a TWO-COUNT narration (the
       lab-1 paragraph carries one count; this synthetic
       narration carries two) — both states bind, the A10
       condition is satisfied, no A1/A2/A12 violation.
  F-B  Swapped anchors: the same two states with their
       anchors exchanged — A1 must refuse (the machinery
       catches a swapped binding, not just a missing one).
  F-C  A dual-resolution caption: a UnitGrid2 caption that
       fits at 1920x1080 but not at 960x540 must throw at
       the small resolution (the A7 envelope's own method:
       the layout's manifest build at both resolutions).
  F-D  A 0.4-type segment in a NEW total (900) on
       TimeBreakdown2 — the A5 pixel floor refuses it
       (also covered by the successor suite; repeated here
       as the screen's named fixture).
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

FF = (Path.home() / "workspace/studio-work/kit-wt-labfix"
      / "TOOLCHAIN/FROZEN_FORMAT_V1")
sys.path.insert(0, str(FF / "tools"))
import validate_shotlist as vs  # noqa: E402

fails = []


def expect(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name +
          (f" — {detail}" if detail and not cond else ""))
    if not cond:
        fails.append(name)


CUES = {
    "X01": {"text": "Three of every ten banks failed in the "
                    "first year of the panic.",
            "span_start": 0.0, "span_end": 4.0},
    "X02": {"text": "By the second year, seven of every ten "
                    "were gone.",
            "span_start": 4.0, "span_end": 8.0}}


def ug_shot(swap=False):
    a1 = "seven of every ten" if swap else "three of every ten"
    a2 = "three of every ten" if swap else "seven of every ten"
    return {"shot_id": "FX-UG", "template": "UnitGrid2",
            "start": 0.0, "duration_s": 8.0,
            "narration": {"cue_ids": ["X01", "X02"]},
            "props": {"chart": {
                "total": 10,
                "states": [
                    {"highlighted": 3, "countText": "3 OF 10",
                     "cue": "X01", "anchor": a1,
                     "anchor_onset_s": 0.5, "reveal": [0.45, 1.85]},
                    {"highlighted": 7, "countText": "7 OF 10",
                     "cue": "X02", "anchor": a2,
                     "anchor_onset_s": 4.5, "reveal": [4.45, 5.85]}],
                "reveal": [0.2, 7.6], "out": 8.0},
                "source": "Fixture"}}


v = vs.Violations()
vs.check_mechanism_bindings(v, ug_shot(), CUES, 0.2)
expect("F-A: two bound UnitGrid2 states on a two-count "
       "narration pass A1/A2/A12", not v.items, str(v.items))
v = vs.Violations()
vs.check_mandatory_by_condition(v, ug_shot(), CUES)
expect("F-A: A10 satisfied by the two declared states",
       not v.items, str(v.items))

v = vs.Violations()
vs.check_mechanism_bindings(v, ug_shot(swap=True), CUES, 0.2)
expect("F-B: swapped anchors are refused by A1",
       any("LABFIX-A1" in it for it in v.items), str(v.items))


def manifest(doc, w, h):
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "s.json"
        p.write_text(json.dumps(doc))
        out = Path(td) / "m.json"
        r = subprocess.run(
            ["node", "tools/build_manifest.mjs", str(p), str(out),
             str(w), str(h), "30"],
            cwd=FF, capture_output=True, text=True)
        return r.returncode == 0, (r.stderr + r.stdout)


# F-C runs through the full validator (A7 is a derivation
# check inside it, not a build throw): the screening
# shotlist with LAB_06's caption swapped. The lab-1 F-1
# caption (50 chars) is ADMITTED by UnitGrid2 — the fitted
# plate honestly widens the envelope — and a 61-char
# caption is REFUSED by A7 at both resolutions.
PK = FF.parent.parent / "docs/ledger/task/lab-screen-2026-12"
RT = Path.home() / "workspace/studio-work/runtime/lab-screen"


def validate_with_caption(cap):
    doc = json.loads((PK / "shotlist2.json").read_text())
    for s in doc["shots"]:
        if s["shot_id"] == "LAB_06":
            s["props"]["caption"]["text"] = cap
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "s.json"
        p.write_text(json.dumps(doc))
        r = subprocess.run(
            ["python3", "-B", "tools/validate_shotlist.py",
             "--shotlist", str(p), "--pool", str(PK / "pool.json"),
             "--cues", str(RT / "scenes/cues.json"),
             "--assets-dir", str(RT / "scenes/assets"),
             "--narration", str(PK / "narration.md")],
            cwd=FF, capture_output=True, text=True)
        return r.stdout + r.stderr


out = validate_with_caption(
    "FIVE OF EVERY TWENTY-FIVE SQUARES ARE PAID IN GOLD")
expect("F-C: the lab-1 F-1 caption (50 chars) is admitted "
       "by UnitGrid2's fitted-plate envelope",
       out.startswith("VALIDATOR PASS"), out[:200])
out = validate_with_caption(
    "FIVE OF EVERY TWENTY-FIVE SQUARES ARE PAID IN GOLD "
    "COIN TODAY")
expect("F-C: a 61-char caption is refused by A7 at both "
       "resolutions",
       "LABFIX-A7" in out and "960x540" in out
       and "1920x1080" in out, out[:300])

tiny = {"shots": [{
    "shot_id": "FX-TB", "template": "TimeBreakdown2",
    "start": 0.0, "duration_s": 10.0, "asset": {"file": "a.jpg"},
    "props": {"chart": {
        "beforeLabel": "YEAR ONE", "afterLabel": "YEAR TWO",
        "beforeTotal": 900, "afterTotal": 900,
        "segments": [
            {"label": "SURVIVORS", "before": 899.6,
             "beforeText": "899.6", "after": 899.6,
             "afterText": "899.6"},
            {"label": "DUST", "before": 0.4, "beforeText": "0.4",
             "after": 0.4, "afterText": "0.4"}],
        "reveal": [0.3, 9.0], "out": 10.0},
        "title": {"text": "ALMOST ALL OF THEM",
                  "reveal": [0.25, 0.95], "out": 10.0},
        "source": "Fixture"}}]}
ok_t, err_t = manifest(tiny, 1920, 1080)
expect("F-D: a 0.4 segment in a 900 total is refused by "
       "the A5 floor on TimeBreakdown2",
       not ok_t and "540p" in err_t, err_t[:200])

print("ALL PASS" if not fails else f"{len(fails)} FAILURES")
sys.exit(1 if fails else 0)
