#!/usr/bin/env python3
"""build_corrected_asr — the toolchain corrected-ASR builder
(programme item (n), 2026-12-05): assembly-side CORRECTED ASR
for the word-sync audit (lab precedent: 'corrected master ASR
+ adjudications' — the lab's word-sync PASS ran on a corrected
stream, not the raw Whisper file).

Promoted from the per-episode make_corrected_asr.py copies
(E12/E13/E14, near-identical). The sealed voice-stage ASR
(asr-words.json) is never edited. It carries Whisper's known
artefacts, all adjudicated in the sealed voice audit (the
master speaks the locked words):
  * dropped words (no atom at all),
  * compressed digit atoms ('about $300' for four spoken words),
  * glued phrase atoms,
  * name mishears ('Aldridge' for 'Aldrich'),
  * padded/overlapping end stamps.

Derivation (deterministic; every non-obvious step logged):
  * atoms are assigned to cues by their start inside the cue span;
  * a form slice beginning inside the span's final half
    millisecond is NOT this cue's: build_cues rounds each
    cue's span start to whole milliseconds (round(..., 3))
    and sets the previous cue's span end to it, so the
    NEXT cue's opening atom — whose rounded start IS the
    boundary — can start up to half a millisecond before
    this cue's span end and be bucketed here by its start.
    Left in the stream it steals the cue's opening match
    (E15_064: difflib anchored the cue's 'in' to that stray
    atom and the cue's four timed tokens collapsed onto
    the next cue's boundary). Such slices are dropped
    from the cue's stream and logged with its dropped
    forms;
  * each atom is expanded with the audit's OWN expand_atom and the
    even sub-slice rule (word_sync_audit.asr_form_stream semantics)
    into a per-cue form stream;
  * locked tokens are split into alignment units on hyphens (so
    'ninety-six' can align to the forms 'ninety','six' of a digit
    atom) and aligned to the form stream with difflib — the same
    matcher build_cues.py uses;
  * a matched token takes its first unit's slice start and its last
    unit's slice end; an unmatched token (dropped by Whisper) is
    interpolated between its matched neighbours;
  * forms matching no locked token in their cue are ASR artefacts
    (mishears, paraphrase tails) and are dropped — logged.
Output: <scenes>/asr-corrected.json (same schema as the raw
file: a list of {word, start, end}) + asr-corrected-log.json.

Run: python3 -B build_corrected_asr.py --packet <packet dir>
     --scenes <runtime scenes dir> --voice <runtime voice dir>
"""
import argparse
import difflib
import hashlib
import importlib.util
import json
from pathlib import Path

KIT_DEFAULT = Path(__file__).resolve().parents[4]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--packet", required=True, type=Path)
    ap.add_argument("--scenes", required=True, type=Path)
    ap.add_argument("--voice", required=True, type=Path)
    ap.add_argument("--kit", type=Path, default=KIT_DEFAULT,
                    help="kit root (word_sync_audit.py lives under it)")
    a = ap.parse_args(argv)
    packet, scenes, voice = a.packet, a.scenes, a.voice

    spec = importlib.util.spec_from_file_location(
        "wsa", a.kit / "TOOLCHAIN/FROZEN_FORMAT_V1/tools/word_sync_audit.py")
    wsa = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(wsa)
    norm = wsa.norm

    raw_bytes = (voice / "asr-words.json").read_bytes()
    raw = json.loads(raw_bytes)
    raw_sha = hashlib.sha256(raw_bytes).hexdigest()

    # Item-9 cross-check (v2.12): the stream this corrected ASR
    # derives from must be byte-identical to the stream the voice
    # stage sealed into narration-alignment.json. The E11/E12
    # defect was a scene-side stream silently differing from the
    # sealed one; fail loudly here.
    alignment = json.loads((packet / "narration-alignment.json").read_text())
    assert raw_sha == alignment["asr_sha256"], (
        f"ITEM-9 CROSS-CHECK FAILED: raw ASR sha {raw_sha} != sealed "
        f"alignment asr_sha256 {alignment['asr_sha256']}")
    print(f"item-9 cross-check PASS: raw ASR sha256 == sealed alignment "
          f"asr_sha256 ({raw_sha})")
    cues = json.loads((scenes / "cues.json").read_text())["spans"]

    for c in cues:
        c["_atoms"] = []
    for w in raw:
        for c in cues:
            if c["span_start"] - 1e-9 <= w["start"] < c["span_end"] - 1e-9:
                c["_atoms"].append(w)
                break
        else:
            cues[-1]["_atoms"].append(w)

    # build_cues rounds span starts to whole milliseconds:
    # a slice starting within the final half millisecond
    # of the span is the next cue's opening atom, misfiled
    # by that rounding (see the module docstring).
    BOUNDARY_EPS = 0.0005

    def form_stream(atoms, cue, skipped):
        out = []
        for w in atoms:
            parts = w["word"].split()
            if not parts:
                continue
            step = (w["end"] - w["start"]) / len(parts)
            for k, part in enumerate(parts):
                ps = w["start"] + k * step
                pe = w["start"] + (k + 1) * step
                for f in wsa.expand_atom(part):
                    if f:
                        if ps >= cue["span_end"] - BOUNDARY_EPS:
                            skipped.append((f, ps, pe))
                        else:
                            out.append((f, ps, pe))
        return out

    log = {"raw_asr_sha256": raw_sha,
           "sealed_alignment_asr_sha256": alignment["asr_sha256"],
           "item9_crosscheck": "PASS",
           "dropped_forms": [],
           "interpolated_tokens": [], "matched_tokens": 0, "tokens": 0}
    corrected = []

    for c in cues:
        tokens = [t for t in c["text"].split() if norm(t)]
        # alignment units: (token_index, unit_norm)
        units = []
        for ti, t in enumerate(tokens):
            for u in norm(t).split("-") if "-" in t else [norm(t)]:
                if u:
                    units.append((ti, u))
        skipped = []
        forms = form_stream(c["_atoms"], c, skipped)
        for f in skipped:
            log["dropped_forms"].append(
                {"cue": c["id"], "form": f[0],
                 "at": round(f[1], 3)})
        fn = [f[0] for f in forms]
        un = [u for _, u in units]
        sm = difflib.SequenceMatcher(a=un, b=fn, autojunk=False)
        unit_form = [None] * len(units)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                for k in range(i2 - i1):
                    unit_form[i1 + k] = j1 + k
        matched_forms = {j for j in unit_form if j is not None}
        for j, f in enumerate(forms):
            if j not in matched_forms:
                log["dropped_forms"].append(
                    {"cue": c["id"], "form": f[0], "at": round(f[1], 3)})
        # per-token stamps from its units
        stamps = []
        ui = 0
        for ti, t in enumerate(tokens):
            my = []
            while ui < len(units) and units[ui][0] == ti:
                my.append(unit_form[ui])
                ui += 1
            got = [forms[j] for j in my if j is not None]
            if got:
                stamps.append((got[0][1], got[-1][2]))
                log["matched_tokens"] += 1
            else:
                stamps.append(None)
                log["interpolated_tokens"].append({"cue": c["id"], "token": t})
            log["tokens"] += 1
        # interpolate stamp-less tokens between matched neighbours
        prev_start = c["span_start"]
        prev_end = c["span_start"]
        idx = 0
        while idx < len(tokens):
            if stamps[idx] is not None:
                prev_start = stamps[idx][0]
                prev_end = stamps[idx][1]
                idx += 1
                continue
            run = idx
            while run < len(tokens) and stamps[run] is None:
                run += 1
            next_start = stamps[run][0] if run < len(tokens) else c["span_end"]
            n = run - idx
            lo = prev_end
            if next_start - lo < 0.09 * n:
                # zero-gap seam (Whisper merged the phrase tail into
                # the boundary atom): borrow the run's time from the
                # tail of the preceding matched token's span, so the
                # interpolated tokens land strictly inside this cue
                # instead of collapsing onto its end boundary
                lo = max(prev_start + 0.05, next_start - 0.09 * n)
            step = (next_start - lo) / n if n else 0.0
            for m in range(idx, run):
                s0 = lo + (m - idx) * step
                stamps[m] = (s0, s0 + step)
            idx = run
        for t, (s0, e0) in zip(tokens, stamps):
            corrected.append({"word": t, "start": round(s0, 4),
                              "end": round(e0, 4)})

    # Whisper's padded atoms overlap; clamp starts to be
    # non-regressing (the audit's stamp invariant), ends floored
    # at the start.
    prev = 0.0
    for e in corrected:
        e["start"] = max(e["start"], prev)
        e["end"] = max(e["end"], e["start"])
        prev = e["start"]

    # Clamp each atom's end at the next atom's start, so the
    # corrected stream TILES instead of overlapping (E12
    # preflight, 2026-12-01: a padded end crossing the next cue's
    # span start read as the next shot's first spoken word).
    # Trimming a padded tail to the next word's onset matches
    # what a listener hears; starts are untouched, so every
    # onset-derived window is stable.
    for i in range(len(corrected) - 1):
        corrected[i]["end"] = min(corrected[i]["end"],
                                  corrected[i + 1]["start"])
        corrected[i]["end"] = max(corrected[i]["end"],
                                  corrected[i]["start"])

    scenes.mkdir(parents=True, exist_ok=True)
    (scenes / "asr-corrected.json").write_text(json.dumps(corrected, indent=1))
    log["entries"] = len(corrected)
    log["raw_entries"] = len(raw)
    (scenes / "asr-corrected-log.json").write_text(json.dumps(log, indent=1))
    print(f"corrected ASR: {len(corrected)} entries from {len(raw)} raw atoms; "
          f"{log['matched_tokens']}/{log['tokens']} tokens matched, "
          f"{len(log['interpolated_tokens'])} interpolated, "
          f"{len(log['dropped_forms'])} dropped forms")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
