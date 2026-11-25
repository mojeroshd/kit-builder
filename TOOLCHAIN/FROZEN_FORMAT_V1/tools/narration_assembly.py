#!/usr/bin/env python3
"""Narration-bound statement assembly (v2.7, Group A1).

The E9 word-order scramble happened because the episode build
derived BOTH the on-screen text and its order from ASR atoms
sorted by their (corruptible) start stamps: four atoms stamped
~0.5 s early sorted to the front of their word groups and the
sentences rendered scrambled, while every downstream check —
which compared the shotlist against the same ASR — passed.

This module is the root fix, as a shared library function the
episode builds consume: the display text and its order come
from the LOCKED NARRATION, always. ASR supplies TIMINGS ONLY.
Each narration token is paired with its spoken atom through
word_sync_audit's pairing (the same machinery that audits);
the emitted words[] entries carry the narration's own tokens
in the narration's own order, with `at` taken from the paired
atom's onset. When pairing fails, assembly RAISES — a build
that cannot bind its text to the audio stops, it does not
fall back to ASR order. ASR stamp corrections travel through
the A5 timing-correction record (word_sync_audit), never
through silent reordering here.
"""
from __future__ import annotations

import word_sync_audit as wsa


def assemble_words(text, start, end, asr_words, variants=frozenset()):
    """Build the words[] entries for one statement.

    text: the locked narration text for the shot (exactly what
    will be rendered). start/end: the shot's span (episode
    seconds). asr_words: the ASR atom list (episode seconds).
    variants: adjudicated spelling pairs (word_sync_audit's
    voice-stage record), as in the audit.

    Returns [{text, at}] with `at` shot-relative, in narration
    order. Raises ValueError listing every pairing problem —
    assembly fails closed.
    """
    tokens = text.split()
    dummy = {"shot_id": "assembly", "start": start, "end": end,
             "template": "KineticStatement",
             "props": {"statement": {
                 "text": text,
                 "words": [{"text": t, "at": 0.0} for t in tokens]}}}
    pairs, problems, _entries = wsa.pair_shot(dummy, asr_words,
                                              variants)
    if problems:
        raise ValueError(
            "narration-bound assembly failed: " + "; ".join(problems))
    out = []
    prev_onset = None
    for tok, pair in zip(tokens, pairs):
        if pair["onset"] is None:
            # Unspoken punctuation rides the previous word, as
            # in the audit.
            if prev_onset is None:
                raise ValueError(
                    f"narration-bound assembly failed: leading "
                    f"unspoken token {tok!r} has no word to ride")
            at = prev_onset
        else:
            # A straddling first word's onset can precede the
            # shot by a few frames; a reveal cannot.
            at = max(0.0, pair["onset"] - start)
            prev_onset = at
        out.append({"text": tok, "at": round(at, 3)})
    return out


def assemble_shotlist(shotlist, asr_words, variants=frozenset()):
    """Assemble words[] for every words-mode KineticStatement in
    a shotlist dict. Returns {shot_id: [{text, at}]}. Raises on
    the first shot whose text cannot be bound to the audio."""
    out = {}
    for shot in shotlist["shots"]:
        st = (shot.get("props") or {}).get("statement") or {}
        if shot.get("template") == "KineticStatement" \
                and st.get("text") and not st.get("groups"):
            out[shot["shot_id"]] = assemble_words(
                st["text"], shot["start"], shot["end"],
                asr_words, variants)
    return out
