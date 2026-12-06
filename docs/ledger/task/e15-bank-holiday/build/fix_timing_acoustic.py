#!/usr/bin/env python3
"""E15 Gate 4, amendment A34 — two timing corrections, both
proven on the real packet before this script ran:

1. Boundary snap. The shotlist/cue boundaries were the
   corrected ASR's atom boundaries rounded to 3 decimals;
   every atom boundary at x.xxx9 rounded UP, so the next
   shot's first atom starts 0.0001 s BEFORE the previous
   shot's end — the narration assembly's leftover scan
   (correctly) reads it as speech the statement omits, at
   28 boundaries, uniformly 0.0001 s. E14's grid has
   shot end == next atom start exactly. This script moves
   each shared boundary that sits <1 ms above an atom
   start DOWN to that atom start (shotlist + cue spans
   together), and refuses any larger move.

2. Acoustic re-assembly. The statement words/groups are
   re-assembled with the master WAV's measured silences
   (narration_assembly, the same inputs still_preflight's
   assembly layer uses), so every reveal sits at its
   acoustic onset (lib-2.16). Only `at` values change;
   every text must match the baked shotlist exactly.
"""
import json
import sys
from pathlib import Path

TOOLS = Path.home() / "workspace/studio-work/kit-wt-e15" / \
    "TOOLCHAIN/FROZEN_FORMAT_V1/tools"
sys.path.insert(0, str(TOOLS))
import acoustic_onsets as ao  # noqa: E402
import narration_assembly as na  # noqa: E402
import word_sync_audit as wsa  # noqa: E402

PKT = Path.home() / "workspace/studio-work/kit-wt-e15" / \
    "docs/ledger/task/e15-bank-holiday"
RT = Path.home() / "workspace/studio-work/runtime/e15"

shotlist = json.loads((PKT / "shotlist.json").read_bytes())
cues = json.loads((PKT / "build/cues.json").read_bytes())
asr_doc = json.loads((RT / "scenes/asr-corrected.json").read_bytes())
asr_words = asr_doc["words"] if isinstance(asr_doc, dict) else asr_doc
atom_starts = sorted(float(w["start"]) for w in asr_words)


def snap(value):
    """The atom start in [value-0.001, value), else None."""
    cands = [a for a in atom_starts if value - 0.001 <= a < value]
    return cands[-1] if len(cands) == 1 else None


moved = []
shots = shotlist["shots"]
for i, s in enumerate(shots[:-1]):
    end = float(s["end"])
    target = snap(end)
    if target is None:
        continue
    assert abs(end - target) <= 0.001, (s["shot_id"], end, target)
    s["end"] = target
    shots[i + 1]["start"] = target
    moved.append((s["shot_id"], end, target))
for s in shots:
    s["duration_s"] = round(float(s["end"]) - float(s["start"]), 4)
print(f"boundaries snapped: {len(moved)}")
for sid, old, new in moved:
    print(f"  {sid}: {old} -> {new}")

cue_moved = 0
for span in cues["spans"]:
    for key in ("span_start", "span_end"):
        v = float(span[key])
        target = snap(v)
        if target is not None:
            span[key] = target
            cue_moved += 1
print(f"cue span edges snapped: {cue_moved}")

# contiguity + order assertions
for i, s in enumerate(shots[:-1]):
    assert float(s["end"]) == float(shots[i + 1]["start"]), s["shot_id"]
    assert float(s["start"]) < float(s["end"]), s["shot_id"]

cue_ends = wsa.cue_end_map(cues)
silences = ao.silence_intervals_from_wav(
    RT / "voice/narration_master.wav")
print(f"silences measured: {len(silences)}")
assembled = na.assemble_shotlist(shotlist, asr_words, frozenset(),
                                 cue_ends=cue_ends, silences=silences)
changed = 0
for shot in shots:
    exp = assembled.get(shot["shot_id"])
    if exp is None:
        continue
    st = (shot.get("props") or {}).get("statement") or {}
    if isinstance(exp, dict):
        got, want = st.get("groups") or [], exp["groups"]
        assert len(got) == len(want), (shot["shot_id"], "groups")
        for g, w in zip(got, want):
            assert g.get("text") == w["text"], (shot["shot_id"], g, w)
            if abs(float(g.get("at", -9)) - w["at"]) > 0.0005:
                changed += 1
            g["at"] = w["at"]
    else:
        got = st.get("words") or []
        assert len(got) == len(exp), (shot["shot_id"], "words")
        for g, w in zip(got, exp):
            assert g.get("text") == w["text"], (shot["shot_id"], g, w)
            if abs(float(g.get("at", -9)) - w["at"]) > 0.0005:
                changed += 1
            g["at"] = w["at"]
print(f"re-assembled: {len(assembled)} statement(s), "
      f"{changed} reveal time(s) moved to their acoustic onsets")

(PKT / "shotlist.json").write_text(
    json.dumps(shotlist, indent=1, ensure_ascii=False) + "\n")
(PKT / "build/cues.json").write_text(
    json.dumps(cues, indent=1, ensure_ascii=False) + "\n")
(RT / "scenes/cues.json").write_text(
    json.dumps(cues, indent=1, ensure_ascii=False) + "\n")
print("shotlist + cues written (packet build/ and runtime scenes/)")
