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

Library v2.5 (post-E9 fix build; shora 2026-11-24): three pairing
classes the v2.4 auditor could not express, each of which false-failed
E9's correct shotlist (94 pairings, zero real timing violations):
  (iv) SYMMETRIC DIGIT EXPANSION — a display digit token (`1944`,
       `$42.22`, `15`) expands with the SAME expand_atom used for ASR
       atoms, so a digit token pairs against the ASR's digit atom (or
       its spoken word atoms) form-for-form. A wrong digit against
       speech (`1944` displayed, `1945` spoken) still fails: the
       expanded forms differ.
  (v) GLUED ATOM SPLITTING — an ASR atom whose text contains spaces
       (`to $40`, `at $35.`) is split into sub-words BEFORE pairing,
       each sub-word carrying an evenly divided slice of the atom's
       span — the exact split the episode build performs when it
       derives display `at` values from the same atoms. A display
       token timed from a different split falls outside its
       sub-word's span and still fails.
  (vi) ADJUDICATED SPELLING VARIANTS — a display token may pair with
       a differently-spelled ASR form (`defences` vs `defenses`,
       `Connally` vs `connolly`) ONLY when the exact normalized pair
       is recorded in the episode's voice-stage adjudication record
       (--adjudications JSON: {"variants": [{"display": ..., "asr":
       ...}]}). There is no general allowlist: a variant with no
       record — or a pair the record does not name — still fails.
       The record is consumed by hash (the CLI prints its SHA-256;
       still_preflight binds it into the preflight record), so a
       record cannot be edited silently after the fact.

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
                     [--adjudications VOICE_ADJUDICATIONS.json]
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
    """Spoken word forms for a non-negative integer, the full
    realistic narration range (units through billions).

    v2.6 (red-team A1): the v2.5 form returned [str(n)] for
    n >= 10000, so a correctly-timed display token like "$12,500"
    expanded to the bogus single form "12500" against ASR's
    "twelve thousand five hundred" — a false FAIL that also
    desynced the pairing cursor for every later token in the
    statement. The recursion is now uniform: each scale
    (thousand / million / billion) spells its multiplier with
    the same function, so the expansion matches the spoken forms
    at any magnitude a money-history narration can reach."""
    if n < 20:
        return [ONES[n]]
    if n < 100:
        t, r = divmod(n, 10)
        return [TENS[t]] + ([ONES[r]] if r else [])
    if n < 1000:
        h, r = divmod(n, 100)
        out = [ONES[h], "hundred"]
        return out + (num_words(r) if r else [])
    for scale, name in ((10 ** 9, "billion"), (10 ** 6, "million"),
                        (10 ** 3, "thousand")):
        if n >= scale:
            q, r = divmod(n, scale)
            out = num_words(q) + [name]
            return out + (num_words(r) if r else [])
    raise AssertionError(f"num_words: unhandled {n}")


def norm(s: str) -> str:
    """Token identity form. v2.6 (red-team A2): the apostrophe is
    SIGNIFICANT — the v2.5 form stripped it, so "We'll" and "Well"
    (and "it's"/"its", "they're"/"their") normalised to the same
    string and a script typo paired clean against different
    speech. Curly apostrophes fold to straight ones first (a
    representation difference between the two pipelines, not an
    identity difference — the L393 symmetry rule)."""
    s = s.lower().replace("’", "'").replace("‘", "'")
    return re.sub(r"[^a-z0-9']", "", s)


def expand_atom(word: str) -> list[str]:
    """Atom or display token -> spoken word forms (normalized).

    ONE expansion shared by the ASR side and the display side
    (v2.5 symmetric digit pairing): a leading `$` and trailing
    sentence punctuation are stripped for the numeric test, so
    `$42.22`, `42.22` and the ASR atom `$42.22` all expand alike;
    the decimal part expands as `point` + digit words, so a wrong
    decimal digit against speech still differs and fails.
    """
    core = word.strip()
    if core.startswith("$"):
        core = core[1:]
    core = core.rstrip(".,;:!?")
    m = re.fullmatch(r"(\d[\d,]*)(\.\d+)?(%)?", core)
    if m and core[0].isdigit():
        n = int(m.group(1).replace(",", ""))
        forms = [norm(w) for w in num_words(n)]
        if m.group(2):
            forms.append("point")
            forms += [ONES[int(d)] for d in m.group(2)[1:]]
        if m.group(3):
            forms.append("percent")
        return forms
    return [norm(word)]


def asr_form_stream(win_words):
    """ASR atoms in the window -> flat spoken-form stream.

    Each entry: (form, span_start, span_end, sub_index, n_sub) where
    the span is the (sub-)atom's OWN slice of time. Glued multi-word
    atoms are split on whitespace first, the atom's span divided
    evenly across its parts — the build's own split rule, so a
    display `at` derived from that split lands on the same slice the
    auditor reconstructs (v2.5 class (v)).
    """
    forms = []
    for w in win_words:
        parts = w["word"].split()
        if not parts:
            continue
        step = (w["end"] - w["start"]) / len(parts)
        for k, part in enumerate(parts):
            p_start = w["start"] + k * step
            p_end = w["start"] + (k + 1) * step
            fs = expand_atom(part)
            for j, f in enumerate(fs):
                forms.append((f, p_start, p_end, j, len(fs)))
    return forms


def load_adjudications(path):
    """Load a voice-stage adjudication record (v2.5 class (vi)).

    Returns (variant_pairs, sha256_hex): variant_pairs is a set of
    (display_norm, asr_norm) tuples. The file's hash is returned so
    callers can bind the exact record they consumed. A malformed
    record raises ValueError — the audit fails closed rather than
    guessing at a record it cannot parse.
    """
    import hashlib
    raw = Path(path).read_bytes()
    doc = json.loads(raw.decode("utf-8"))
    pairs = set()
    for v in doc.get("variants") or []:
        d, a = norm(str(v["display"])), norm(str(v["asr"]))
        if not d or not a or d == a:
            raise ValueError(
                f"adjudication record {path}: bad variant entry {v!r}")
        pairs.add((d, a))
    if not pairs:
        raise ValueError(
            f"adjudication record {path}: no variants recorded")
    return pairs, hashlib.sha256(raw).hexdigest()


def pair_shot(shot, asr_words, variants=frozenset()):
    """Pair display tokens with ASR onsets.

    Returns (pairs, problems): pairs = list of dicts per display token
    {token, onset (episode-abs or None), continuation (bool),
     atom_end}; problems = list of strings. `variants` is the set of
    adjudicated (display_norm, asr_norm) spelling pairs from the
    episode's voice-stage adjudication record (v2.5 class (vi));
    empty by default — an unrecorded variant never pairs.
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
    forms = asr_form_stream(win)
    pairs = []
    cur = 0
    for i, tok in enumerate(tokens):
        nt = norm(tok)
        if nt == "":
            pairs.append({"token": tok, "onset": None, "continuation": False,
                          "atom_end": None, "frac": 0.0})
            continue
        expected = expand_atom(tok)
        if expected != [nt]:
            # Numeric/currency display token (v2.5 class (iv)): the
            # next len(expected) ASR forms must equal the token's own
            # expansion exactly — form-for-form, so a wrong digit
            # against speech fails here.
            window = forms[cur:cur + len(expected)]
            got = [f for f, *_ in window]
            if got == expected and window:
                f0 = window[0]
                pairs.append({"token": tok, "onset": f0[1],
                              "continuation": f0[3] > 0,
                              "atom_end": window[-1][2],
                              "frac": (f0[3] / f0[4]) if f0[4] else 0.0})
                cur += len(expected)
            else:
                problems.append(
                    f"token {i} {tok!r}: no ASR match in window "
                    f"(got {''.join(got)!r})")
                pairs.append({"token": tok, "onset": None,
                              "continuation": False, "atom_end": None,
                              "frac": 0.0})
                cur += max(1, len(window))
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
            # Adjudicated spelling variant (v2.5 class (vi)): the
            # token may pair with the SINGLE next ASR form when the
            # exact pair is in the voice-stage record. Nothing else
            # is tolerated — no fuzzy matching, no allowlist.
            if cur < len(forms) and (nt, forms[cur][0]) in variants:
                f, astart, aend, sub, n_sub = forms[cur]
                pairs.append({"token": tok, "onset": astart,
                              "continuation": sub > 0, "atom_end": aend,
                              "frac": (sub / n_sub) if n_sub else 0.0,
                              "variant": forms[cur][0]})
                cur += 1
                continue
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


def audit(shotlist, asr_words, early_tol, late_tol, variants=frozenset()):
    violations = []
    stats = {"words_mode_shots": 0, "words_checked": 0, "variant_pairs": 0}
    shots = sorted(shotlist["shots"], key=lambda s: s["start"])
    for shot in shots:
        st = (shot["props"] or {}).get("statement") or {}
        if shot["template"] == "KineticStatement" and st.get("words"):
            stats["words_mode_shots"] += 1
            sid = shot["shot_id"]
            pairs, problems = pair_shot(shot, asr_words, variants)
            stats["variant_pairs"] += sum(
                1 for p in pairs if p.get("variant"))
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
    ap.add_argument("--adjudications", default=None,
                    help="voice-stage adjudication record (JSON) naming "
                         "the spelling variants this episode's voice "
                         "stage adjudicated; variants pair ONLY when "
                         "recorded here (v2.5 class (vi))")
    args = ap.parse_args()
    limits = json.loads(Path(args.limits).read_text(encoding="utf-8"))
    gates = limits.get("gates") or {}
    early = gates.get("word_sync_early_tolerance_s", 0.05)
    late = gates.get("word_sync_late_tolerance_s", 0.20)
    shotlist = json.loads(Path(args.shotlist).read_text(encoding="utf-8"))
    asr_doc = json.loads(Path(args.asr).read_text(encoding="utf-8"))
    asr = asr_doc["words"] if isinstance(asr_doc, dict) else asr_doc
    variants = frozenset()
    if args.adjudications:
        try:
            variants, adj_sha = load_adjudications(args.adjudications)
        except (ValueError, KeyError, TypeError,
                json.JSONDecodeError) as e:
            print(f"FAIL — adjudication record unusable: {e}")
            return 1
        print(f"adjudications: {len(variants)} variant pair(s) from "
              f"{args.adjudications} (sha256 {adj_sha})")
    violations, stats = audit(shotlist, asr, early, late, variants)
    print(f"word-sync audit: {stats['words_mode_shots']} words-mode shots, "
          f"{stats['words_checked']} words checked "
          f"({stats['variant_pairs']} adjudicated variant pair(s), "
          f"tolerances -{early:.2f}/+{late:.2f} s)")
    if violations:
        print(f"FAIL — {len(violations)} violation(s):")
        for v in violations:
            print(f"  - {v}")
        return 1
    print("PASS — every word reveals at its spoken onset; no stale elements")
    return 0


if __name__ == "__main__":
    sys.exit(main())
