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


def assemble_words(text, start, end, asr_words, variants=frozenset(),
                   cue_end=None):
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
    if cue_end is not None:
        # v2.10 (lab F-SYNC-3): the same cue-end reference the
        # audit uses, so assembly and audit judge the boundary
        # exemption against the same edge.
        dummy["cue_end"] = cue_end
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


def assemble_groups(text, groups, start, end, asr_words,
                    variants=frozenset(), cue_end=None):
    """Expected per-group reveal times for a groups-mode
    statement (v2.9, item 20): the same pairing the audit runs
    (word_sync_audit's groups path), returning [{text, at}]
    with `at` shot-relative — the spoken onset of the group's
    first token, clamped like the words path. Raises when the
    groups do not tile the statement text or pairing fails."""
    tokens = text.split()
    entries = []
    pos = 0
    for g in groups:
        for t in g["text"].split():
            if pos >= len(tokens) or tokens[pos] != t:
                raise ValueError(
                    "narration-bound assembly failed: groups do "
                    "not tile the statement text")
            entries.append({"text": t, "at": g["at"]})
            pos += 1
    if pos != len(tokens):
        raise ValueError(
            "narration-bound assembly failed: groups do not "
            "tile the statement text")
    dummy = {"shot_id": "assembly", "start": start, "end": end,
             "template": "KineticStatement",
             "props": {"statement": {"text": text,
                                     "words": entries}}}
    if cue_end is not None:
        dummy["cue_end"] = cue_end  # v2.10 (lab F-SYNC-3)
    pairs, problems, _entries = wsa.pair_shot(dummy, asr_words,
                                              variants)
    if problems:
        raise ValueError(
            "narration-bound assembly failed: "
            + "; ".join(problems))
    out = []
    gi = 0
    prev_onset = None
    for g in groups:
        first = pairs[gi] if gi < len(pairs) else None
        gi += len(g["text"].split())
        if first is None or first["onset"] is None:
            if prev_onset is None:
                raise ValueError(
                    f"narration-bound assembly failed: leading "
                    f"group {g['text']!r} has no spoken onset to "
                    f"ride")
            at = prev_onset
        else:
            at = round(max(0.0, first["onset"] - start), 3)
            prev_onset = at
        out.append({"text": g["text"], "at": at})
    return out


def assemble_shotlist(shotlist, asr_words, variants=frozenset(),
                      cue_ends=None):
    """Assemble words[] for every words-mode KineticStatement in
    a shotlist dict, and expected group reveals for every
    groups-mode one (v2.9, item 20 — v2.7 skipped groups-mode,
    so the preflight assembly check could not see those shots
    at all). Returns {shot_id: [{text, at}]} for words-mode
    and {shot_id: {"groups": [{text, at}]}} for groups-mode.
    Raises on the first shot whose text cannot be bound to
    the audio."""
    out = {}
    for shot in shotlist["shots"]:
        st = (shot.get("props") or {}).get("statement") or {}
        if shot.get("template") != "KineticStatement" \
                or not st.get("text"):
            continue
        cue_end = wsa._shot_cue_end(shot, cue_ends) \
            if cue_ends else None
        if st.get("groups") and not st.get("words"):
            out[shot["shot_id"]] = {"groups": assemble_groups(
                st["text"], st["groups"], shot["start"],
                shot["end"], asr_words, variants, cue_end=cue_end)}
        elif not st.get("groups"):
            out[shot["shot_id"]] = assemble_words(
                st["text"], shot["start"], shot["end"],
                asr_words, variants, cue_end=cue_end)
    return out
