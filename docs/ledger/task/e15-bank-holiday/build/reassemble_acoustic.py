#!/usr/bin/env python3
"""E15 Gate 4, amendment A34: re-assemble the shotlist's
statement words/groups against the narration master's
ACOUSTIC onsets (lib-2.16), exactly as still_preflight's
assembly layer re-derives them (same inputs: the corrected
ASR stream, the cue ends, no spelling variants, the
master's measured silences). Only `at` values may change;
every text must match the baked shotlist exactly, or the
script refuses."""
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
asr_doc = json.loads((RT / "scenes/asr-corrected.json").read_bytes())
asr_words = asr_doc["words"] if isinstance(asr_doc, dict) else asr_doc
cue_ends = wsa.cue_end_map(json.loads((PKT / "build/cues.json").read_bytes()))
silences = ao.silence_intervals_from_wav(RT / "voice/narration_master.wav")
print(f"silences measured: {len(silences)}")

assembled = na.assemble_shotlist(shotlist, asr_words, frozenset(),
                                 cue_ends=cue_ends, silences=silences)
changed = 0
for shot in shotlist["shots"]:
    exp = assembled.get(shot["shot_id"])
    if exp is None:
        continue
    st = (shot.get("props") or {}).get("statement") or {}
    if isinstance(exp, dict):
        got, want = st.get("groups") or [], exp["groups"]
        assert len(got) == len(want), (shot["shot_id"], "group count")
        for g, w in zip(got, want):
            assert g.get("text") == w["text"], (shot["shot_id"], g, w)
            if abs(float(g.get("at", -9)) - w["at"]) > 0.0005:
                changed += 1
            g["at"] = w["at"]
    else:
        got = st.get("words") or []
        assert len(got) == len(exp), (shot["shot_id"], "word count")
        for g, w in zip(got, exp):
            assert g.get("text") == w["text"], (shot["shot_id"], g, w)
            if abs(float(g.get("at", -9)) - w["at"]) > 0.0005:
                changed += 1
            g["at"] = w["at"]

out = json.dumps(shotlist, indent=1, ensure_ascii=False) + "\n"
(PKT / "shotlist.json").write_text(out)
print(f"re-assembled: {len(assembled)} statement(s), "
      f"{changed} reveal time(s) moved to their acoustic onsets")
