#!/usr/bin/env python3
"""Lean release contract (شورا decision, 2026-12-06) — the ONE
advisory predicate every consumer applies.

Six checks block a release: claim binding, the licence
record, design-time framing, word-sync, render integrity
and the final-film viewing. The face/framing layers the
calibration proved miscalibrated against shipped,
owner-approved episodes are ADVISORY: executed and
reported, never blocking. A preflight record carries
those layers' REAL verdicts plus an `advisory` section
naming the contract; a consumer reads a non-PASS verdict
on such a layer as an advisory finding ONLY when the
marking validates here — contract id, non-empty findings,
the focal/face audit's stamp on every validator finding,
findings covering the record's own sections.

This module is the single definition, by design. It lives
in the frozen tools so both directions can reach it
without crossing the tree boundary either way: the
render path (render_chunks' B17-1 preflight-record check)
imports it as a sibling, and the seal
(TOOLCHAIN/SYSTEM/scripts/python/episode_state.py) loads
it lazily through the same frozen-tools path pattern as
the check runner. The frozen tools never import the
SYSTEM tree, and the seal never re-defines this
predicate — a second definition is how the two
consumers drifted apart in the first place (the seal
excused advisory layers from c7bb683 while the render
path kept refusing them, which blocked the E15 Gate 5
smoke). No checker logic, threshold or audit lives
here: this module only reads a record's `advisory`
section against the record's own sections."""

LEAN_RELEASE_CONTRACT = 'lean-release-contract/2026-12-06'
ADVISORY_LAYERS = frozenset({'face_overlap', 'zoom_framing'})
FOCAL_AUDIT_STAMPS = ('focal/face audit', 'focal-face audit')
# The layers whose FAIL verdict can stand under a
# validated advisory marking. The validator is eligible
# only through its focal/face audit (advisory_marking
# enforces that); every other layer keeps its full force.
ADVISORY_CAPABLE_LAYERS = frozenset(
    {'validator'} | ADVISORY_LAYERS)


def advisory_marking(record, layer):
    """The validated lean-contract advisory marking for
    `layer` in a preflight record, or None.

    A marking validates when the record's `advisory`
    section names the lean release contract and carries,
    for this layer, a non-empty findings list of non-empty
    strings. The validator additionally requires every
    listed finding to carry the focal/face audit's own
    stamp — the audit's geometric judgements are the
    advisory class; its absence shapes (a malformed focal,
    a dead map focal, an unreadable image) carry no stamp
    and stay blocking, as does every other validator
    check."""
    if not isinstance(record, dict):
        return None
    adv = record.get('advisory')
    if not isinstance(adv, dict) \
            or adv.get('contract') != LEAN_RELEASE_CONTRACT:
        return None
    layers = adv.get('layers')
    if not isinstance(layers, dict):
        return None
    marking = layers.get(layer)
    if not isinstance(marking, dict):
        return None
    findings = marking.get('findings')
    if not isinstance(findings, list) or not findings \
            or not all(isinstance(f, str) and f.strip()
                       for f in findings):
        return None
    if layer == 'validator':
        if not all(any(stamp in f for stamp in
                       FOCAL_AUDIT_STAMPS) for f in findings):
            return None
    elif layer not in ADVISORY_LAYERS:
        return None
    return marking


def face_advisory_covers(record, marking):
    """Whether a face_overlap advisory marking's findings
    account for the record's OWN face_check content: one
    finding per recorded violation plus one per recorded
    incomplete reason — the count the writer produces.
    A marking listing fewer findings than the record's
    face content carries excuses nothing."""
    fc = record.get('face_check')
    if not isinstance(fc, dict) or marking is None:
        return False
    want = 0
    violations = fc.get('violations')
    if isinstance(violations, list):
        want += len(violations)
    for shot in fc.get('shots') or []:
        if isinstance(shot, dict):
            reasons = shot.get('incomplete_reasons')
            if isinstance(reasons, list):
                want += len(reasons)
    return want > 0 and len(marking.get('findings') or []) == want


def zoom_advisory_covers(record, marking):
    """Whether a zoom_framing advisory marking's findings
    account for the record's OWN zoom section: on a FAIL
    section, one finding per recorded violation — the
    count the writer produces. An INCOMPLETE section's
    reasons are free text; there the validated marking
    plus the layer/section agreement the root-fix checks
    already enforce is the evidence."""
    section = record.get('zoom_framing')
    if not isinstance(section, dict) or marking is None:
        return False
    if str(section.get('status')).upper() == 'FAIL':
        violations = section.get('violations')
        want = len(violations) if isinstance(
            violations, list) else 0
        return want > 0 and len(
            marking.get('findings') or []) == want
    return True


def excused_layers(record):
    """The advisory-capable layers whose FAIL verdict in
    `record` stands under a validated advisory marking —
    the exact excuse the seal applies: the validator
    through its marking alone (every finding stamped by
    the focal/face audit), face_overlap and zoom_framing
    through their marking PLUS findings covering the
    record's own sections. A layer with no verdict, a
    PASS verdict, an unmarked FAIL, or a marking whose
    findings do not cover the record is never excused.
    Window gates and the receipt exit_status are not
    advisory-capable and are never excused here."""
    excused = []
    for layer in ('validator', 'face_overlap',
                  'zoom_framing'):
        marking = advisory_marking(record, layer)
        if marking is None:
            continue
        if layer == 'face_overlap' and not \
                face_advisory_covers(record, marking):
            continue
        if layer == 'zoom_framing' and not \
                zoom_advisory_covers(record, marking):
            continue
        excused.append(layer)
    return excused
