#!/usr/bin/env python3
"""Narration proofing pass (v2.7, Group A4).

Owner directive 2026-11-25: spelling/grammar errors are caught
at TEXT_LOCK, before voice synthesis — not after the film is
produced. E9's locked narration carried the British spelling
"defences" through voice, render and two review rounds because
no stage ever proofed the text itself.

Checks (all deterministic, all fail-closed):
  * British spellings from a curated map (US channel): the
    -ce/-se, -our/-or, -ise/-ize and doubled-l classes that a
    US dictionary alone cannot flag when the British form is
    itself a dictionary word in some lists.
  * Unknown words against a US dictionary — the vendored
    wordlist proof_wordlist_en.txt.gz (v2.9: v2.7 imported
    pyspellchecker opportunistically and SKIPPED this check
    when it was missing, printing PASS with the check unrun;
    the dictionary is now repo data and an unloadable
    dictionary fails the proof). A word in neither the
    dictionary nor the episode allowlist is a spelling
    suspect — capitalized and ALL-CAPS unknowns included
    (v2.9: they used to be notes, so a misspelled name
    passed); the episode records its proper nouns in the
    allowlist, which is the recorded waiver.
  * Doubled words ("the the"), space before punctuation,
    missing space after sentence punctuation, a sentence
    starting lowercase — the grammar-slip classes a wordlist
    cannot see.

The allowlist is episode data (JSON list or one word per
line): names and terms the episode legitimately uses. It is
recorded with the text_lock evidence, so a future reader sees
exactly which words were waved through, and by the record.

Usage: proof_narration.py NARRATION.md [--allowlist FILE]
Exit 0 = clean (notes allowed), 1 = violations.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

BRITISH = {
    "defence": "defense", "defences": "defenses",
    "organised": "organized", "organise": "organize",
    "recognised": "recognized", "recognise": "recognize",
    "behaviour": "behavior", "favour": "favor",
    "favours": "favors", "honour": "honor", "labour": "labor",
    "colour": "color", "centre": "center", "centres": "centers",
    "theatre": "theater", "metre": "meter", "litre": "liter",
    "fulfil": "fulfill",
    "enrol": "enroll", "whilst": "while", "amongst": "among",
    "learnt": "learned", "spelt": "spelled", "cheque": "check",
    "cheques": "checks", "storey": "story", "storeys": "stories",
    "aluminium": "aluminum", "sceptical": "skeptical",
    "practise": "practice", "licence": "license",
    "travelled": "traveled", "travelling": "traveling",
    "traveller": "traveler", "travellers": "travelers",
    "cancelled": "canceled", "cancelling": "canceling",
    "labelled": "labeled", "labelling": "labeling",
    "modelled": "modeled", "modelling": "modeling",
    "fuelled": "fueled", "fuelling": "fueling",
    "dialled": "dialed", "dialling": "dialing",
    "totalled": "totaled", "totalling": "totaling",
    "quarrelled": "quarreled", "marvellous": "marvelous",
    "counsellor": "counselor", "counsellors": "counselors",
    "offence": "offense", "offences": "offenses",
    "pretence": "pretense", "vigour": "vigor",
    "neighbour": "neighbor", "harbour": "harbor",
    "rumour": "rumor", "humour": "humor", "valour": "valor",
    "splendour": "splendor", "rigour": "rigor",
    "armour": "armor", "mould": "mold", "plough": "plow",
    "kerb": "curb", "tyres": "tires", "grey": "gray",
    "pyjamas": "pajamas", "sombre": "somber",
    "meagre": "meager", "ochre": "ocher",
}

_WORD = re.compile(r"[A-Za-z]+(?:'[a-z]+)?")

# Legitimate doubled words (v2.9, audit-4 F6): the past
# perfect "had had" and the complementizer "that that" are
# grammar, not typos.
_DOUBLED_OK = {"had had", "that that"}

_DICTIONARY = None


def _dictionary():
    """The vendored English wordlist (v2.9, audit-4 F5):
    proof_wordlist_en.txt.gz beside this tool (128k words;
    the word set of pyspellchecker's en dictionary, MIT).
    The v2.7 code imported pyspellchecker opportunistically
    and SKIPPED the dictionary check when it was missing —
    printing PROOF PASS with the check unrun. The dictionary
    is now data the repo carries; when it cannot be loaded
    the proof FAILS CLOSED (see proof())."""
    global _DICTIONARY
    if _DICTIONARY is None:
        import gzip
        path = Path(__file__).resolve().parent \
            / "proof_wordlist_en.txt.gz"
        try:
            with gzip.open(path, "rt", encoding="utf-8") as f:
                _DICTIONARY = frozenset(
                    ln.strip() for ln in f if ln.strip())
        except OSError:
            _DICTIONARY = False
    return _DICTIONARY or None


def proof(text: str, allowlist: set[str]):
    violations, notes = [], []
    spell = _dictionary()
    if spell is None:
        violations.append(
            "the proof dictionary (proof_wordlist_en.txt.gz) "
            "could not be loaded — the dictionary check is a "
            "required part of the proof and never passes "
            "unrun (v2.9, harvest-7 audit-4 F5)")
    words = _WORD.findall(text)
    for w in words:
        lw = w.lower()
        if lw in BRITISH:
            violations.append(
                f"British spelling {w!r} — the channel writes US "
                f"English ({BRITISH[lw]!r})")
        elif spell is not None and lw not in allowlist \
                and lw not in spell:
            # v2.9 (audit-4 F5): capitalized and ALL-CAPS
            # unknowns are violations too — they used to be
            # notes, so a misspelled name or a shouted typo
            # passed. Proper nouns belong in the episode
            # allowlist, which is the recorded waiver.
            violations.append(
                f"unknown word {w!r} — spelling suspect; fix it "
                f"or record it in the episode allowlist")
    for m in re.finditer(r"\b(\w+)\s+\1\b", text, re.IGNORECASE):
        if m.group(0).lower() in _DOUBLED_OK:
            continue
        violations.append(f"doubled word: {m.group(0)!r}")
    for m in re.finditer(r"\s+[.,;:!?]", text):
        violations.append(
            f"space before punctuation near {text[max(0, m.start()-20):m.end()]!r}")
    for m in re.finditer(r"[.!?][A-Z]", text):
        if _in_initialism(text, m.start()):
            continue  # U.S. / U.S.A. — the dots are not sentence ends
        violations.append(
            f"missing space after sentence punctuation near "
            f"{text[max(0, m.start()-20):m.end()+10]!r}")
    for m in re.finditer(r"(?:^|[.!?]\s+)([a-z])", text):
        if _in_initialism(text, m.start()):
            continue
        violations.append(
            f"sentence starts lowercase near "
            f"{text[m.start():m.start()+30]!r}")
    return violations, notes


def _in_initialism(text: str, punct_pos: int) -> bool:
    """True when the punctuation at punct_pos belongs to a
    dotted initialism (U.S., U.S.A., D.C.): a capital letter
    immediately before it, itself preceded by a dot or a
    boundary."""
    if punct_pos < 1 or not text[punct_pos - 1].isupper():
        return False
    return punct_pos < 2 or text[punct_pos - 2] in ". \n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("narration")
    ap.add_argument("--allowlist")
    args = ap.parse_args()
    text = Path(args.narration).read_text()
    allow = set()
    if args.allowlist:
        raw = Path(args.allowlist).read_text()
        try:
            allow = {str(x).lower() for x in json.loads(raw)}
        except json.JSONDecodeError:
            allow = {ln.strip().lower() for ln in raw.splitlines()
                     if ln.strip()}
    violations, notes = proof(text, allow)
    for n in notes:
        print(f"note: {n}")
    if violations:
        print(f"PROOF FAIL ({len(violations)}):")
        for v_ in violations:
            print(f"  - {v_}")
        return 1
    print(f"PROOF PASS: {len(_WORD.findall(text))} words, "
          f"{len(notes)} notes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
