#!/usr/bin/env python3
"""E16 Gate 4 (the E15 A34 discipline): re-assemble the
shotlist's statement words/groups against the narration
master's ACOUSTIC onsets (lib-2.16), exactly as
still_preflight's assembly layer re-derives them (same
inputs: the corrected ASR stream, the cue ends, no spelling
variants, the master's measured silences). Only `at` values
may change; every text must match the baked shotlist
exactly, or the script refuses.

Boundary class (verified on this episode's data): two
statements (E16_42, E16_45) end at a cue boundary whose
next cue's first ASR atom is stamped 0.0001 s BEFORE the
rounded cue edge ("That" at 399.8949 against the 399.895
edge; "At" at 430.3149 against 430.315). pair_shot's
leftover rule counts that atom as this statement's
omission; still_preflight's audit() excuses it through
its cross-shot accounting (the form is carried by the
next, non-statement shot's span). For exactly those two
shots this script takes pair_shot's pairs — every token
paired, the ONLY problem the boundary leftover, each
leftover form verified as the next cue's first word
stamped <1 ms before the edge — and applies the same
acoustic refinement and clamping assemble_words performs.
Any other problem refuses the run."""
import json
import sys
from pathlib import Path

TOOLS = Path.home() / "workspace/studio-work/kit-wt-e16" / \
    "TOOLCHAIN/FROZEN_FORMAT_V1/tools"
sys.path.insert(0, str(TOOLS))
import acoustic_onsets as ao  # noqa: E402
import narration_assembly as na  # noqa: E402
import word_sync_audit as wsa  # noqa: E402

PKT = Path.home() / "workspace/studio-work/kit-wt-e16" / \
    "docs/ledger/task/e16-black-friday"
RT = Path.home() / "workspace/studio-work/runtime/e16"

shotlist = json.loads((PKT / "shotlist.json").read_bytes())
asr_doc = json.loads((RT / "scenes/asr-corrected.json").read_bytes())
asr_words = asr_doc["words"] if isinstance(asr_doc, dict) else asr_doc
cue_ends = wsa.cue_end_map(json.loads((PKT / "build/cues.json").read_bytes()))
silences = ao.silence_intervals_from_wav(RT / "voice/candidates/P1-r2.wav")
print(f"silences measured: {len(silences)}")

# assemble_shotlist raises on the first unbindable shot;
# mirror its loop per shot so the two verified boundary
# shots can fall through to the pair_shot path below while
# any other refusal still stops the run.
assembled = {}
refused = {}
for _shot in shotlist["shots"]:
    _st = (_shot.get("props") or {}).get("statement") or {}
    if _shot.get("template") != "KineticStatement" \
            or not _st.get("text"):
        continue
    _ce = wsa._shot_cue_end(_shot, cue_ends)
    try:
        if _st.get("groups") and not _st.get("words"):
            assembled[_shot["shot_id"]] = {"groups": na.assemble_groups(
                _st["text"], _st["groups"], _shot["start"],
                _shot["end"], asr_words, frozenset(), cue_end=_ce,
                silences=silences)}
        elif not _st.get("groups"):
            assembled[_shot["shot_id"]] = na.assemble_words(
                _st["text"], _shot["start"], _shot["end"],
                asr_words, frozenset(), cue_end=_ce,
                silences=silences)
    except ValueError as exc:
        refused[_shot["shot_id"]] = str(exc)
print(f"assembled clean: {len(assembled)}; refused: "
      f"{sorted(refused)}")


def apply_expected(shot, exp):
    """Write the expected `at` values into the shot; return
    the number of reveal times that moved."""
    st = (shot.get("props") or {}).get("statement") or {}
    moved = 0
    if isinstance(exp, dict):
        got, want = st.get("groups") or [], exp["groups"]
        assert len(got) == len(want), (shot["shot_id"], "group count")
        for g, w in zip(got, want):
            assert g.get("text") == w["text"], (shot["shot_id"], g, w)
            if abs(float(g.get("at", -9)) - w["at"]) > 0.0005:
                moved += 1
            g["at"] = w["at"]
    else:
        got = st.get("words") or []
        assert len(got) == len(exp), (shot["shot_id"], "word count")
        for g, w in zip(got, exp):
            assert g.get("text") == w["text"], (shot["shot_id"], g, w)
            if abs(float(g.get("at", -9)) - w["at"]) > 0.0005:
                moved += 1
            g["at"] = w["at"]
    return moved


changed = 0
for shot in shotlist["shots"]:
    exp = assembled.get(shot["shot_id"])
    if exp is not None:
        changed += apply_expected(shot, exp)

# The two boundary shots: assemble_shotlist's map omits any
# shot pair_shot refuses on. Re-derive each from pair_shot's
# pairs under the verified boundary conditions.
missing = [s for s in shotlist["shots"]
           if s["shot_id"] in refused]
assert {s["shot_id"] for s in missing} == {"E16_42", "E16_45"}, \
    [s["shot_id"] for s in missing]
for shot in missing:
    pairs, problems, _entries = wsa.pair_shot(
        shot, asr_words, frozenset())
    assert len(problems) == 1 and \
        problems[0].startswith("spoken forms not shown"), \
        (shot["shot_id"], problems)
    # every token paired (an unpaired token other than an
    # unspoken punctuation rider refuses)
    toks = shot["props"]["statement"]["text"].split()
    assert len(pairs) == len(toks), (shot["shot_id"], "pair count")
    for tok, p in zip(toks, pairs):
        if p["onset"] is None:
            assert wsa.norm(tok) == "", (shot["shot_id"], tok, p)
    # the leftover forms: pair_shot's full form returns them;
    # each must start <1 ms before the shot end (the next
    # cue's first word against the rounded edge)
    _p, _pr, _e, _inc, leftovers = wsa._pair_shot_full_impl(
        shot, asr_words, frozenset())
    assert leftovers, (shot["shot_id"], "no leftovers?")
    for form, astart, _aend in leftovers:
        assert shot["end"] - 0.001 <= astart < shot["end"], \
            (shot["shot_id"], form, astart, shot["end"])
    # rebuild the expected words exactly as assemble_words
    exp = []
    prev_onset = None
    for tok, p in zip(toks, pairs):
        if p["onset"] is None:
            assert prev_onset is not None
            exp.append({"text": tok, "at": prev_onset})
            continue
        onset = ao.refine_onset(p["onset"], p.get("atom_end"),
                                silences)
        at = round(max(0.0, onset - shot["start"]), 3)
        prev_onset = at
        exp.append({"text": tok, "at": at})
    changed += apply_expected(shot, exp)
    print(f"boundary shot {shot['shot_id']}: pairs applied, "
          f"leftovers verified as next-cue heads: "
          f"{[(f, round(a, 4)) for f, a, _ in leftovers]}")

out = json.dumps(shotlist, indent=1, ensure_ascii=False) + "\n"
(PKT / "shotlist.json").write_text(out)
print(f"re-assembled: {len(assembled) + len(missing)} statement(s), "
      f"{changed} reveal time(s) moved to their acoustic onsets")
