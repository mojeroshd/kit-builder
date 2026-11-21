#!/usr/bin/env python3
"""Word-sync audit — Frozen Format pilot iteration -03 (fail-closed).

For every KineticStatement shot in word-by-word mode, compares each
word's recorded reveal time (`statement.words[i].at`, shot-relative)
against the word's spoken onset in the ASR word timings of the sealed
narration master. A word may reveal at its onset, never meaningfully
before it (owner ruling: words appearing before they are spoken is
NOT correct) and not meaningfully after it.

Tolerances come from src/limits.json `gates`:
  word_sync_early_tolerance_s (default 0.05) — reveal may precede the
    ASR onset by at most this much (ASR onset jitter);
  word_sync_late_tolerance_s (default 0.20) — reveal may lag the onset
    by at most this much.

Matching: display tokens are paired with ASR atoms in order inside the
shot's episode window. Normalization lowercases and strips everything
non-alphanumeric, so punctuation variants pair (`it:` == `it,`). A
display token may consume several ASR atoms (`brand-new` == `brand` +
`new`, `tenpenny` == `ten` + `penny`). An ASR numeral atom expands to
word forms (`30%` -> `thirty`, `percent`); the first sub-token pairs
at the atom's onset, later sub-tokens of the same atom are
continuations and must fall inside the atom's span. A pure-punctuation
display token (an em dash) is unspoken: its `at` must equal the
previous token's `at`.

Also checks TOKEN INTEGRITY (one data entry per rendered token — the
-02 B6_C3 bug: a `certificates" —` entry containing a space shifted
every later word by one render slot and left the last token, `not.`,
timed by a silent fallback at 0) and CROSS-SHOT STALENESS (no shot's
last element `out` may extend past the next shot's first spoken word
+ 0.05 s — the stale-card class).

Run on the -02 shot list this audit MUST FAIL (B6_C3). Run on a
correct list it passes. Exit 0 = clean, 1 = violations.

Usage:
  word_sync_audit.py SHOTLIST.json --asr ASR_WORDS.json [--limits PATH]
ASR file shape: {"words": [{"word": str, "start": s, "end": s}, ...]}
in EPISODE-absolute seconds; shot times in the list are also
episode-absolute (`start`), word `at` values are shot-relative.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_LIMITS = HERE.parent / "src" / "limits.json"

ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven",
        "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen",
        "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy",
        "eighty", "ninety"]


def num_words(n: int) -> list[str]:
    if n < 20:
        return [ONES[n]]
    if n < 100:
        t, r = divmod(n, 10)
        return [TENS[t]] + ([ONES[r]] if r else [])
    if n < 1000:
        h, r = divmod(n, 100)
        out = [ONES[h], "hundred"]
        return out + (num_words(r) if r else [])
    if n < 10000:
        th, r = divmod(n, 1000)
        out = num_words(th) + ["thousand"]
        return out + (num_words(r) if r else [])
    return [str(n)]


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def expand_atom(word: str) -> list[str]:
    """ASR atom -> spoken word forms (normalized)."""
    m = re.fullmatch(r"(\d[\d,]*)(\.\d+)?(%)?", word.strip())
    if m and word.strip()[0].isdigit():
        n = int(m.group(1).replace(",", ""))
        forms = [norm(w) for w in num_words(n)]
        if m.group(3):
            forms.append("percent")
        return forms
    return [norm(word)]


def pair_shot(shot, asr_words):
    """Pair display tokens with ASR onsets.

    Returns (pairs, problems): pairs = list of dicts per display token
    {token, onset (episode-abs or None), continuation (bool),
     atom_end}; problems = list of strings.
    """
    st = shot["props"]["statement"]
    tokens = st["text"].split()
    entries = st["words"]
    problems = []
    if len(entries) != len(tokens):
        problems.append(
            f"token integrity: {len(entries)} data entries for {len(tokens)} "
            f"rendered tokens")
        return [], problems
    for i, (e, t) in enumerate(zip(entries, tokens)):
        if e["text"] != t:
            problems.append(
                f"token integrity: words[{i}] {e['text']!r} != token {t!r}")
            return [], problems
    win = [w for w in asr_words
           if shot["start"] - 0.1 <= w["start"] <= shot["end"] + 0.5]
    forms = []  # (form, atom_start, atom_end, sub_index, n_sub)
    for w in win:
        fs = expand_atom(w["word"])
        for j, f in enumerate(fs):
            forms.append((f, w["start"], w["end"], j, len(fs)))
    pairs = []
    cur = 0
    for i, tok in enumerate(tokens):
        nt = norm(tok)
        if nt == "":
            pairs.append({"token": tok, "onset": None, "continuation": False,
                          "atom_end": None, "frac": 0.0})
            continue
        acc = ""
        onset = None
        atom_end = None
        continuation = False
        frac = 0.0
        j = cur
        while j < len(forms) and len(acc) < len(nt):
            f, astart, aend, sub, n_sub = forms[j]
            if onset is None:
                onset = astart
                continuation = sub > 0
                frac = (sub / n_sub) if n_sub else 0.0
            acc += f
            atom_end = aend
            j += 1
        if acc != nt:
            problems.append(
                f"token {i} {tok!r}: no ASR match in window (got {acc!r})")
            pairs.append({"token": tok, "onset": None, "continuation": False,
                          "atom_end": None, "frac": 0.0})
            cur = j
            continue
        cur = j
        pairs.append({"token": tok, "onset": onset,
                      "continuation": continuation, "atom_end": atom_end,
                      "frac": frac})
    return pairs, problems


def element_outs(shot):
    outs = []
    def walk(o):
        if isinstance(o, dict):
            if isinstance(o.get("out"), (int, float)):
                outs.append(o["out"])
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(shot["props"])
    return outs


def audit(shotlist, asr_words, early_tol, late_tol):
    violations = []
    stats = {"words_mode_shots": 0, "words_checked": 0}
    shots = sorted(shotlist["shots"], key=lambda s: s["start"])
    for shot in shots:
        st = (shot["props"] or {}).get("statement") or {}
        if shot["template"] == "KineticStatement" and st.get("words"):
            stats["words_mode_shots"] += 1
            sid = shot["shot_id"]
            pairs, problems = pair_shot(shot, asr_words)
            for p in problems:
                violations.append(f"{sid}: {p}")
            if problems:
                continue
            entries = st["words"]
            prev_at = None
            for i, (pair, e) in enumerate(zip(pairs, entries)):
                at = e["at"]
                if pair["onset"] is None:
                    # unspoken punctuation token: rides the previous word
                    if prev_at is None or abs(at - prev_at) > 0.05:
                        violations.append(
                            f"{sid}: unspoken token {pair['token']!r} at {at:.2f}s "
                            f"does not ride the previous word ({prev_at})")
                    continue
                stats["words_checked"] += 1
                rel = pair["onset"] - shot["start"]
                if pair["continuation"]:
                    lo = pair["onset"] - shot["start"] - early_tol
                    hi = pair["atom_end"] - shot["start"] + late_tol
                    if not (lo - 1e-9 <= at <= hi + 1e-9):
                        violations.append(
                            f"{sid}: word {i} {pair['token']!r} at {at:.2f}s outside "
                            f"its ASR atom span [{lo:.2f}, {hi:.2f}]")
                elif at < rel - early_tol - 1e-9:
                    violations.append(
                        f"{sid}: word {i} {pair['token']!r} reveals at {at:.2f}s, "
                        f"{rel - at:.2f}s BEFORE its spoken onset {rel:.2f}s")
                elif at > rel + late_tol + 1e-9:
                    violations.append(
                        f"{sid}: word {i} {pair['token']!r} reveals at {at:.2f}s, "
                        f"{at - rel:.2f}s AFTER its spoken onset {rel:.2f}s")
                prev_at = at
    # Cross-shot staleness: no element may outlive the next shot's
    # first spoken word.
    for idx, shot in enumerate(shots[:-1]):
        nxt = shots[idx + 1]
        outs = element_outs(shot)
        if not outs:
            continue
        last_out = shot["start"] + max(outs)
        first_next = None
        for w in asr_words:
            if w["start"] >= nxt["start"] - 0.05:
                first_next = w["start"]
                break
        if first_next is not None and last_out > first_next + 0.05 + 1e-9:
            violations.append(
                f"{shot['shot_id']}: last element out at {last_out:.2f}s extends "
                f"{last_out - first_next:.2f}s past the next shot's first spoken "
                f"word at {first_next:.2f}s (stale element)")
    return violations, stats


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("shotlist")
    ap.add_argument("--asr", required=True)
    ap.add_argument("--limits", default=str(DEFAULT_LIMITS))
    args = ap.parse_args()
    limits = json.loads(Path(args.limits).read_text(encoding="utf-8"))
    gates = limits.get("gates") or {}
    early = gates.get("word_sync_early_tolerance_s", 0.05)
    late = gates.get("word_sync_late_tolerance_s", 0.20)
    shotlist = json.loads(Path(args.shotlist).read_text(encoding="utf-8"))
    asr = json.loads(Path(args.asr).read_text(encoding="utf-8"))["words"]
    violations, stats = audit(shotlist, asr, early, late)
    print(f"word-sync audit: {stats['words_mode_shots']} words-mode shots, "
          f"{stats['words_checked']} words checked "
          f"(tolerances -{early:.2f}/+{late:.2f} s)")
    if violations:
        print(f"FAIL — {len(violations)} violation(s):")
        for v in violations:
            print(f"  - {v}")
        return 1
    print("PASS — every word reveals at its spoken onset; no stale elements")
    return 0


if __name__ == "__main__":
    sys.exit(main())
