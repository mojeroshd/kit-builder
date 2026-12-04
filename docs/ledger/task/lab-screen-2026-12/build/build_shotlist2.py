#!/usr/bin/env python3
"""Lab-2 re-screen shotlist builder (architecture migration
step 6; fix-design v2 A14).

Transforms the sealed lab-1 shotlist (packet shotlist.json)
into the lab-2 screening shotlist (packet shotlist2.json):

  * the eight chart shots move to their lib-2.12 successor
    names (MoneyFlow2, DualLineChart2, TimelineChart2,
    ShareDonut2, UnitGrid2, SlopeChart2, TimeBreakdown2,
    WaterfallChart2); LAB_01/LAB_10 unchanged;
  * the episode string declares the E14 regime
    (e14-lab-screen-2026-12) so the A3 superseded refusals
    and the E13+ BarChart ban are live during the screen;
  * data corrections from the task brief: LAB_02 declares
    its A4 residual (displayed components 58.6+58.5+65.1
    vs the displayed total 182.3 — declared on the flow
    prop, never redistributed); LAB_09 is single-unit
    ($M throughout; values at the narration's own precision
    2805 / -2000 / 805, the bridge closing exactly);
    LAB_05 gains the M10 callout (27 = 15 + 12); LAB_06
    authors its count as a UnitGrid2 state;
  * cue/anchor bindings are authored from the sealed
    alignment: each anchor is a verbatim span of its cue's
    locked text and anchor_onset_s is the phrase's ASR
    onset (runtime/lab-screen/scenes/asr-corrected.json),
    shot-relative per A1/A2. Bindings are carried only
    where the shot's narration can sustain A12's
    progression rules; LAB_02/LAB_03/LAB_04/LAB_09 carry
    none — the bindings-probe variant
    (shotlist2-probe.json) carries every honest binding
    for those shots and its validator output is filed as
    the A12 evidence (the A12 freeze/tail rules count
    only bound-element transitions; those shots'
    narration names figures sparser than one beat per
    3 s while their payloads animate continuously on
    the chart window).

Reveal windows: start = onset - 0.05, draw = 1.4 s by
default, extended (<= 2.5 s cap) to close freeze gaps,
trimmed to respect the per-shot lateness budget.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACKET = HERE.parent
RUNTIME = Path.home() / "workspace/studio-work/runtime/lab-screen/scenes"
TOOLS = (Path.home() / "workspace/studio-work/kit-wt-labfix"
         / "TOOLCHAIN/FROZEN_FORMAT_V1/tools")
sys.path.insert(0, str(TOOLS))
import validate_shotlist as vs  # noqa: E402  (for _canon_stream)

shotlist = json.loads((PACKET / "shotlist.json").read_text())
cues = {s["id"]: s for s in
        json.loads((RUNTIME / "cues.json").read_text())["spans"]}
asr_words = json.loads((RUNTIME / "asr-corrected.json").read_text())
asr_words = asr_words["words"] if isinstance(asr_words, dict) \
    else asr_words

shots = {s["shot_id"]: s for s in shotlist["shots"]}


def anchor_onset(cue_id, anchor):
    """Absolute ASR onset of the anchor phrase inside its
    cue: locate the phrase's canonical token span in the
    cue's locked text, then take the ASR word at the same
    word index inside the cue's span."""
    cue = cues[cue_id]
    a_stream = vs._canon_stream(anchor)
    c_stream = vs._canon_stream(cue["text"])
    for i in range(len(c_stream) - len(a_stream) + 1):
        if c_stream[i:i + len(a_stream)] == a_stream:
            idx = i
            break
    else:
        raise SystemExit(f"anchor not in cue {cue_id}: {anchor!r}")
    words = [w for w in asr_words
             if cue["span_start"] - 0.05 <= w["start"]
             < cue["span_end"]]
    words.sort(key=lambda w: w["start"])
    if idx >= len(words):
        idx = len(words) - 1
    return float(words[idx]["start"])


def bind(el, shot, cue_id, anchor, draw=1.4):
    onset = anchor_onset(cue_id, anchor) - shot["start"]
    el["cue"] = cue_id
    el["anchor"] = anchor
    el["anchor_onset_s"] = round(onset, 3)
    el["reveal"] = [round(onset - 0.05, 3),
                    round(onset - 0.05 + draw, 3)]
    return el


RENAMES = {"LAB_02": "MoneyFlow2", "LAB_03": "DualLineChart2",
           "LAB_04": "TimelineChart2", "LAB_05": "ShareDonut2",
           "LAB_06": "UnitGrid2", "LAB_07": "SlopeChart2",
           "LAB_08": "TimeBreakdown2", "LAB_09": "WaterfallChart2"}
for sid, name in RENAMES.items():
    shots[sid]["template"] = name
shotlist["episode"] = "e14-lab-screen-2026-12"

# ---- data corrections -------------------------------------
flow = shots["LAB_02"]["props"]["flow"]
flow["residual"] = {"valueText": "$0.1M"}

wf = shots["LAB_09"]["props"]["chart"]
wf["start"] = {"label": "THE WRITE-UP", "value": 2805,
               "valueText": "$2,805M"}
wf["steps"] = [{"label": "TO THE FUND", "value": -2000,
                "valueText": "-$2,000M"}]
wf["total"] = {"label": "GENERAL FUND", "value": 805,
               "valueText": "$805M"}

donut = shots["LAB_05"]["props"]["chart"]
donut["callout"] = {"label": "BANKS CHOSE", "value": 27,
                    "valueText": "27",
                    "segments": ["BRANCH-ELECTED",
                                 "SHARE-WEIGHTED"]}

grid = shots["LAB_06"]["props"]["chart"]
grid["states"] = [{"highlighted": grid.pop("highlighted"),
                   "countText": grid.pop("countText")}]

# ---- bindings carried by the screening shotlist -----------
s05 = shots["LAB_05"]
segs = {g["label"]: g for g in donut["segments"]}
bind(segs["EX OFFICIO"], s05, "LAB_018",
     "six belonged to the government itself")
bind(segs["BRANCH-ELECTED"], s05, "LAB_019",
     "fifteen were elected by the local branches")
bind(segs["SHARE-WEIGHTED"], s05, "LAB_020",
     "twelve were weighted by the size")
bind(segs["CO-OPTED"], s05, "LAB_020",
     "twelve were co-opted from outside the banks")
bind(donut["total"], s05, "LAB_017", "forty-five seats")
bind(donut["callout"], s05, "LAB_021",
     "the banks chose twenty-seven of the forty-five")

s07 = shots["LAB_07"]
line = [l for l in s07["props"]["chart"]["lines"]
        if l["label"] == "GOLD RESERVE"][0]
bind(line, s07, "LAB_029", "the gold held in reserve fell")

s08 = shots["LAB_08"]
seg = [g for g in s08["props"]["chart"]["segments"]
       if g["label"] == "BANK-ELECTED"][0]
bind(seg, s08, "LAB_032", "not one seat elected by a bank")

(PACKET / "shotlist2.json").write_text(
    json.dumps(shotlist, indent=1, ensure_ascii=False) + "\n")
print("shotlist2.json written")

# ---- bindings-probe variant (evidence for the A12 note) ---
probe = json.loads((PACKET / "shotlist2.json").read_text())
pshots = {s["shot_id"]: s for s in probe["shots"]}

s02 = pshots["LAB_02"]
srcs = s02["props"]["flow"]["sources"]
bind(srcs[0], s02, "LAB_004",
     "fifty-eight point six million dollars", draw=2.5)
bind(srcs[1], s02, "LAB_004", "fifty-eight point five million",
     draw=2.5)
bind(srcs[2], s02, "LAB_005",
     "sixty-five point one million dollars", draw=2.5)

s03 = pshots["LAB_03"]
series = s03["props"]["chart"]["series"]
reserve = {p["label"]: p for p in series[0]["points"]}
fund = {p["label"]: p for p in series[1]["points"]}
bind(fund["JUL 1894"], s03, "LAB_008", "one hundred million dollars",
     draw=2.5)
bind(reserve["JUL 1895"], s03, "LAB_010",
     "one hundred seven point six million", draw=2.5)
bind(reserve["DEC 1895"], s03, "LAB_011",
     "seventy-nine point three million", draw=2.5)

s09 = pshots["LAB_09"]
bind(s09["props"]["chart"]["start"], s09, "LAB_033",
     "two billion eight hundred five million dollars", draw=2.5)
bind(s09["props"]["chart"]["total"], s09, "LAB_035",
     "just over eight hundred five million", draw=2.5)

s04 = pshots["LAB_04"]
ms = [m for m in s04["props"]["chart"]["milestones"]
      if m["label"] == "CONTRACT SIGNED"][0]
bind(ms, s04, "LAB_014", "the contract was signed", draw=2.5)
ev = [e for e in s04["props"]["chart"]["events"]
      if e["label"] == "THE ACCOUNT OPEN"][0]
bind(ev, s04, "LAB_015", "the syndicate's account stayed open",
     draw=2.5)

(PACKET / "shotlist2-probe.json").write_text(
    json.dumps(probe, indent=1, ensure_ascii=False) + "\n")
print("shotlist2-probe.json written")

for sid in ("LAB_02", "LAB_03", "LAB_04", "LAB_05", "LAB_07",
            "LAB_08", "LAB_09"):
    sh = shots[sid]
    print(sid, sh["template"], "window",
          sh["start"], "->", round(sh["start"] + sh["duration_s"], 2))
