#!/usr/bin/env python3
"""episode_build — the library home of the episode-build
helpers (v2.11, Class J + the Batch 9 adoptions).

Until this batch the builders existed only as per-episode
runtime copies (runtime/<ep>/scenes/build/), copied
forward episode to episode; a fix applied to one copy
fixed nothing for the next episode (Batch 0 §8.2). This
module is the one shared home. It carries:

- `build_cue_spans` — cue spans from locked sentences +
  ASR atoms (item 37). Boundaries derive from the first
  MATCHED atom of the next sentence; a sentence with no
  matched atom emits NO span and is recorded INCOMPLETE
  — never a midpoint guess, never a silent zero-width
  tile (the E8/E9/lab midpoint copies and the E10 copy's
  retained silent fill are the deleted shapes).
- `asset_guard` — the dup/unused guard (item 36),
  computed over the FULL shotlist/pool documents. The
  branch-local used-assets list the E10 builder's guard
  consumed is deleted as a mechanism: the guard reads
  the documents themselves, so a doubled asset on
  non-credit shots is caught by the guard itself.
- `apply_pool_proposal` — the promoted pool generator's
  write path (item 38 adoption): Batch 2's
  `pool_src.membership_errors` decides; an unrecorded
  removal refuses and writes nothing.
- `write_bytes_json` / `write_bytes_text` — the
  byte-identity writers (K2a adoption): every artifact
  the promoted builders write goes out in binary mode,
  so the bytes a later stage hashes are the bytes
  written, on any platform.

Exit vocabulary (check_runner): 0 OK, 1 FAIL/refusal,
3 INCOMPLETE.
"""

import argparse
import difflib
import json
import re
import sys
from pathlib import Path

import csv_io
import pool_src

EXIT_OK = 0
EXIT_FAIL = 1
EXIT_INCOMPLETE = 3


def _norm(word):
    return re.sub(r"[^a-z0-9]", "", word.lower())


# ----------------------------------------------------------------
# Byte-identity writers (K2a adoption)
# ----------------------------------------------------------------

def write_bytes_json(path, obj, indent=1):
    """Write `obj` as JSON bytes: UTF-8, no platform
    newline translation, no trailing newline added —
    the shipped packet-artifact byte shape, produced
    under the byte-identity contract."""
    Path(path).write_bytes(
        json.dumps(obj, indent=indent,
                   ensure_ascii=False).encode("utf-8"))


def write_bytes_text(path, text):
    """Write text as UTF-8 bytes, untranslated."""
    Path(path).write_bytes(text.encode("utf-8"))


# ----------------------------------------------------------------
# Class J — cue spans (item 37)
# ----------------------------------------------------------------

def build_cue_spans(sentences, words, total_end):
    """Derive cue spans for locked `sentences` from the
    ASR atom list `words` ([{word, start, end}]).

    `sentences` is a list of dicts carrying at least
    `id` and `text`, in locked order; extra keys (para,
    beat, ...) are carried into the emitted spans.

    Returns {"spans": [...], "incomplete": [...]}.
    A span's start is its sentence's first MATCHED atom;
    windows tile across the EMITTED spans (each span's
    end is the next emitted span's start; the first
    emitted span starts at 0.0; the last emitted span
    ends at `total_end` when the final sentence emitted
    a span). A sentence with no matched atom emits no
    span and lands in `incomplete` with its reason — its
    speech is assigned to no one, and the INCOMPLETE
    record is what stops the packet sealing clean. When
    the final sentence is incomplete, the last emitted
    span ends at its own last matched atom's end, NOT
    at total_end: extending it would silently tile the
    unmatched sentence's speech into its neighbour —
    the deleted fallback in a new costume.
    """
    locked_tokens = []  # (sentence_index, norm)
    for si, sentence in enumerate(sentences):
        for tok in sentence["text"].split():
            n = _norm(tok)
            if n:
                locked_tokens.append((si, n))
    asr_tokens = [_norm(w["word"]) for w in words]
    matcher = difflib.SequenceMatcher(
        a=[t for _, t in locked_tokens], b=asr_tokens,
        autojunk=False)
    asr_pos = [None] * len(locked_tokens)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                asr_pos[i1 + k] = j1 + k

    ranges = []  # per sentence: [first, last] matched atom idx | None
    for si in range(len(sentences)):
        idx = [asr_pos[k]
               for k, (s2, _) in enumerate(locked_tokens)
               if s2 == si and asr_pos[k] is not None]
        ranges.append([min(idx), max(idx)] if idx else None)

    incomplete = [{"id": sentences[si]["id"],
                   "reason": "no matched atom"}
                  for si in range(len(sentences))
                  if ranges[si] is None]
    # Batch 15 (item G): the SPOKEN bounds — the cue's
    # own first/last matched atoms. A sentence whose
    # spoken bounds are degenerate (its last matched
    # atom ends at or before its first starts — corrupt
    # ASR stamps) emits NO span and is INCOMPLETE: a
    # zero-length or negative cue is never written.
    spoken = {}
    for si in range(len(sentences)):
        if ranges[si] is None:
            continue
        cs = round(words[ranges[si][0]]["start"], 3)
        ce = round(words[ranges[si][1]]["end"], 3)
        if ce <= cs:
            incomplete.append(
                {"id": sentences[si]["id"],
                 "reason": "degenerate spoken bounds: "
                           f"first matched atom starts at "
                           f"{cs} but the last ends at {ce}"})
            ranges[si] = None
        else:
            spoken[si] = (cs, ce)
    emitted = [si for si in range(len(sentences))
               if ranges[si] is not None]

    spans = []
    for pos, si in enumerate(emitted):
        a_lo = ranges[si][0]
        if pos + 1 < len(emitted):
            a_hi = ranges[emitted[pos + 1]][0] - 1
        else:
            a_hi = ranges[si][1]
        span = dict(sentences[si])
        span["span_start"] = round(words[a_lo]["start"], 3)
        span["span_end"] = round(words[a_hi]["end"], 3)
        # The cue times ride BESIDE the tiling spans
        # (Batch 9's contract is untouched): the SRT is
        # written from these, so cue 1 starts when its
        # sentence is actually spoken (not forced to
        # 0.0) and no cue holds through a long silence
        # past its own last spoken word.
        span["cue_start"], span["cue_end"] = spoken[si]
        spans.append(span)
    for p, q in zip(spans, spans[1:]):
        p["span_end"] = q["span_start"]
    if spans:
        spans[0]["span_start"] = 0.0
        if emitted[-1] == len(sentences) - 1:
            spans[-1]["span_end"] = round(total_end, 3)
    spans = _merge_extend_cues(spans, total_end)
    return {"spans": spans, "incomplete": incomplete}


# The reading floor validate_srt enforces (publication_
# step's constants, restated here as the builder's half
# of the one contract — the values are the D6 shape:
# duration >= max(1.2 s, words / 6 wps)).
_CUE_MIN_HOLD_S = 1.2
_CUE_MAX_WPS = 6.0
_CUE_MIN_GAP_S = 0.08


def _merge_extend_cues(spans, total_end):
    """Make every cue ABLE to satisfy the reading floor
    (v2.11 Batch 17, B17-3, U-4): a cue whose spoken
    span is shorter than its floor first EXTENDS its
    cue_end toward the floor, clamped 80 ms before the
    next cue's start (the last cue clamps at
    total_end); a cue that still cannot reach the
    floor — back-to-back short sentences tiling the
    timeline — MERGES with the next span (one displayed
    cue carrying both sentences' text, the word stream
    preserved; the merged span records its sentence
    ids in `merged_ids`). Spans whose spoken duration
    already meets the floor are untouched, so the
    Batch-9 tiling and the spoken-bounds contract are
    unchanged for ordinary sentences."""
    def floor_of(group):
        words = sum(len(sp["text"].split())
                    for sp in group)
        return max(_CUE_MIN_HOLD_S,
                   words / _CUE_MAX_WPS)

    out = []
    i = 0
    while i < len(spans):
        group = [spans[i]]
        while True:
            start = group[0]["cue_start"]
            spoken_end = group[-1]["cue_end"]
            nxt = spans[i + len(group)] \
                if i + len(group) < len(spans) else None
            limit = (nxt["cue_start"] - _CUE_MIN_GAP_S) \
                if nxt is not None else total_end
            end = max(spoken_end,
                      min(start + floor_of(group), limit))
            if end - start >= floor_of(group) - 1e-9 \
                    or nxt is None:
                break
            group.append(nxt)
        first = dict(group[0])
        if len(group) > 1:
            first["text"] = " ".join(
                sp["text"] for sp in group)
            first["merged_ids"] = [sp["id"]
                                   for sp in group]
            first["span_end"] = group[-1]["span_end"]
        first["cue_end"] = round(end, 3)
        out.append(first)
        i += len(group)
    return out


# ----------------------------------------------------------------
# Class J — the dup/unused guard (item 36)
# ----------------------------------------------------------------

def _pool_asset_ids(pool):
    assets = (pool or {}).get("assets") or {}
    if isinstance(assets, dict):
        return list(assets.keys())
    return [a["asset_id"] for a in assets]


def asset_guard(shotlist, pool):
    """Dup/unused verdicts computed over the FULL
    shotlist and pool documents — the documents are the
    only input; no builder branch state exists to
    consult, so a doubled asset is caught however its
    shots are templated or credited.

    Returns {"duplicates": [...], "unused": [...]},
    both sorted: duplicates = asset ids bound to more
    than one shot; unused = pool asset ids bound to no
    shot."""
    used = {}
    for shot in (shotlist or {}).get("shots") or []:
        aid = shot.get("asset_id")
        if aid:
            used[aid] = used.get(aid, 0) + 1
    duplicates = sorted(a for a, n in used.items() if n > 1)
    unused = sorted(a for a in _pool_asset_ids(pool)
                    if a not in used)
    return {"duplicates": duplicates, "unused": unused}


# ----------------------------------------------------------------
# Adoption — the promoted pool generator's write path
# ----------------------------------------------------------------

def apply_pool_proposal(current, proposed, deletions,
                        out_path):
    """Apply a pool-src regeneration proposal under
    Batch 2's membership contract. Returns the list of
    membership errors; when it is non-empty the
    proposal is REFUSED and nothing is written. A clean
    proposal is written through the byte writer."""
    errors = pool_src.membership_errors(current, proposed,
                                        deletions)
    if errors:
        return errors
    write_bytes_json(out_path, proposed)
    return []


# ----------------------------------------------------------------
# CLI: make_cues (the promoted cue builder)
# ----------------------------------------------------------------

def _recover_sentences(map_rows, body):
    """Locate each map sentence's token run in the
    locked body (the lineage mechanism): cue TEXT is
    sliced from the locked body itself, never retyped
    from the map."""
    body = re.sub(r"\[S\d+\]", "", body)
    body = re.sub(r"\s+", " ", body).strip()
    body_tokens = []  # (norm, char_start, char_end)
    for m in re.finditer(r"\S+", body):
        t = _norm(m.group(0))
        if t:
            body_tokens.append((t, m.start(), m.end()))
    sentences = []
    cursor = 0
    for r in map_rows:
        toks = [t for t in
                (_norm(t) for t in r["sentence"].split()) if t]
        found = None
        for i in range(cursor,
                       len(body_tokens) - len(toks) + 1):
            if [b[0] for b in body_tokens[i:i + len(toks)]] \
                    == toks:
                found = i
                break
        if found is None:
            raise ValueError(
                f"map sentence not found in the locked "
                f"body: {r['sentence_id']}")
        j = found + len(toks) - 1
        end_char = body_tokens[j][2]
        if end_char < len(body) and body[end_char] == '"':
            end_char += 1
        sentences.append({
            "id": r["sentence_id"],
            "para": r.get("paragraph_id"),
            "beat": r.get("beat_id"),
            "text": body[body_tokens[found][1]:end_char]})
        cursor = j + 1
    return sentences


def _ts(sec):
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", ",")


def make_cues_main(argv=None):
    ap = argparse.ArgumentParser(
        prog="make_cues",
        description="Library cue builder (v2.11, Class "
                    "J): locked sentences -> cue spans "
                    "from ASR atoms.")
    ap.add_argument("--map", required=True,
                    help="narration-map CSV (sentence_id, "
                         "sentence, paragraph_id, beat_id)")
    ap.add_argument("--narration", required=True,
                    help="the locked narration text file")
    ap.add_argument("--asr-words", required=True,
                    help="ASR words JSON (a list, or "
                         "{'words': [...]})")
    ap.add_argument("--total-end", required=True,
                    type=float,
                    help="master duration in seconds")
    ap.add_argument("--out-dir", required=True)
    a = ap.parse_args(argv)

    with open(a.map, newline="",
              encoding="utf-8") as fh:
        rows = list(csv_io.dict_reader(fh))
    raw = Path(a.narration).read_text(encoding="utf-8")
    body = raw.split("\n\n", 1)[1] if raw.startswith("#") \
        else raw
    sentences = _recover_sentences(rows, body)
    words = json.loads(
        Path(a.asr_words).read_text(encoding="utf-8"))
    if isinstance(words, dict):
        words = words["words"]

    result = build_cue_spans(sentences, words, a.total_end)
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    cues = {"spans": result["spans"]}
    if result["incomplete"]:
        cues["incomplete"] = result["incomplete"]
    write_bytes_json(out / "cues.json", cues)
    # The SRT carries the CUE (spoken) bounds, not the
    # tiling spans — one contract with
    # publication_step.validate_srt, which asserts each
    # cue against the sealed alignment's spoken span at
    # the ±100 ms construction bound (OQ-11).
    srt = [f"{i}\n{_ts(sp['cue_start'])} --> "
           f"{_ts(sp['cue_end'])}\n{sp['text']}\n"
           for i, sp in enumerate(result["spans"], 1)]
    write_bytes_text(out / "captions.srt", "\n".join(srt))
    print(f"make_cues: {len(result['spans'])} span(s), "
          f"{len(result['incomplete'])} incomplete")
    if result["incomplete"]:
        for inc in result["incomplete"]:
            print(f"INCOMPLETE: {inc['id']}: {inc['reason']}")
        return EXIT_INCOMPLETE
    return EXIT_OK


# ----------------------------------------------------------------
# CLI: gen_pool_src (the promoted pool generator's apply path)
# ----------------------------------------------------------------

def gen_pool_src_main(argv=None):
    ap = argparse.ArgumentParser(
        prog="gen_pool_src",
        description="Apply a pool-src regeneration "
                    "proposal under the membership "
                    "contract (v2.11; Batch 2's pool_src "
                    "+ Batch 9 adoption).")
    ap.add_argument("--current", required=True)
    ap.add_argument("--proposed", required=True)
    ap.add_argument("--deletions", default=None,
                    help="JSON list of recorded deletion "
                         "entries {asset_id, by, date, "
                         "reason}")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)

    current = json.loads(
        Path(a.current).read_text(encoding="utf-8"))
    proposed = json.loads(
        Path(a.proposed).read_text(encoding="utf-8"))
    deletions = []
    if a.deletions:
        deletions = json.loads(
            Path(a.deletions).read_text(encoding="utf-8"))
    errors = apply_pool_proposal(current, proposed,
                                 deletions, a.out)
    if errors:
        for e in errors:
            print(f"REFUSED: {e}")
        return EXIT_FAIL
    print(f"gen_pool_src: wrote {a.out} "
          f"({len(proposed.get('assets') or [])} asset(s))")
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(make_cues_main())
