"""One hash-bound stage record per episode (owner decision, 2026-11-19).

The record (``episode-state.json``) lives with the episode's packet
or project state so it survives checkpoint/restore. Each stage
entry binds an artifact by SHA-256; an entry is valid only while
the artifact on disk still matches. The hard transitions verify
the previous stage before running:

    text_lock     requires comparison
    voice         requires text_lock
    full_render   requires scene_sample (enforced on the Studio side)
    final_package requires full_render

Gates check existence and integrity of evidence only, never
quality. Discovery walks up from a starting path. When no record
exists nearby, the gate fails closed (audit 2026-11-22, finding
2): the only inactive case left is a pre-system episode whose
directory carries an explicit legacy marker
(``legacy-no-record.json`` with the episode name and the reason
no record exists) — an unmarked absence is an error, never a
silent pass. Canonical form: the record without ``state_sha256``,
JSON with sorted keys, two-space indent, UTF-8, trailing newline;
``state_sha256`` is the SHA-256 of that encoding. Artifact paths
are relative to the record's directory and must stay inside it.

Chain binding (audit 2026-11-22, finding 4): every entry sealed
by this tooling carries ``sealed_on`` (the calendar date the
entry was actually sealed, distinct from the stage's own
``date``) and ``prev_digest`` (the SHA-256 of the previous
stage entry exactly as stored, or None for the first recorded
stage). Verification recomputes the chain for every entry that
carries ``sealed_on``; entries sealed before the mechanism
existed carry neither field and verify exactly as before.
A stage's ``date`` may not precede the previous stage's date
or lie in the future, so a preserved historical date on a
re-sealed entry is always exposed by its ``sealed_on``.

Byte source (audit 2026-11-22, E6 closure): a stage artifact
may be a large media file kept out of git (gitignored MP4s).
Such an entry may carry ``byte_source`` naming where the sealed
bytes live (a GitHub prerelease repo/tag/asset). The binding
intent is unchanged — whenever the bytes are present their hash
is checked — but an absent artifact with a recorded byte source
reports as ``in-release`` instead of a bare STALE, and gate
errors name the source to fetch the bytes from.

Stage rules (owner decision, 2026-11-20): a record created by this
tooling carries the top-level marker ``stage_rules`` and is
*rules-bound*. Sealing or verifying a stage of a rules-bound
record fails closed on the stage's hard rules
(``docs/STAGE_RULES.md``): the machine-checkable rules are read
from the stage entry itself (voice: ``checks.synthesis_requests``
— the planned main takes — must be present and within the era
ceiling: at most ``MAX_SYNTHESIS_REQUESTS`` under the legacy
ceiling, and exactly one from ``SINGLE_TAKE_FROM`` under the
single-take rule; ``checks.repair_requests`` must
be present; repairs of acoustically proven defects are counted
separately from the cap, and when any occurred
``checks.repair_log`` must reference the voice record file that
logs each repair with its defect proof and post-repair
verification — rule [K06] under the owner's counting ruling of
2026-11-20, docs/DECISIONS.md); every other hard rule of the stage must carry an
attestation line in the entry (``attestations``: one entry per
rule id in ``ATTESTATION_RULES``, status ``done``, or ``na`` with
a non-empty reason). Records without the marker predate the
system (E2–E5) and are grandfathered: their entries are checked
for existence and integrity only, exactly as before.

Rule effective dates (owner decision, 2026-11-22): a hard rule
adopted after a stage entry was sealed does not retroactively
invalidate that entry. ``RULE_EFFECTIVE_DATES`` records the
adoption date of such a rule; the rule binds a stage entry only
when the entry's own date is on or after that date (an
unparseable entry date fails closed and the rule binds). An
entry recorded earlier may still carry the attestation — early
compliance is not an error.

Waivers (owner decision, 2026-11-22): an attestation may instead
be answered ``waived``, naming a row of the exceptions register
(``docs/exceptions-register.json``; the same rows are rendered
for humans in docs/STAGE_RULES.md). The gate loads the register
and fails closed unless the named row exists, covers the same
rule, and is unexpired on the stage entry's own date; a
structurally defective register (an empty field, an unparseable
expiry, a duplicated id, or more than one renewal row for one
rule+path) fails every waiver claim. Legacy is hard-defined by
``LEGACY_CUTOFF``: a markerless record may present a waiver at
all only when every stage entry predates the cutoff — a newer
record cannot claim legacy to dodge the register. The register
path may be overridden with the ``EPISODE_STATE_EXCEPTIONS_REGISTER``
environment variable (the test suite uses fixture registers).

Cold review (owner decision, 2026-11-22): a scene_sample or
full_render entry dated on or after ``COLD_REVIEW_CUTOFF`` must
carry a structured ``cold_review`` record — {file_sha256, routes,
triage_ref} — proving a cold first-viewer review of the exact
delivered file ran before delivery to the owner: file_sha256 must
equal the entry's own recorded artifact hash (a re-render
invalidates the review), routes must include ``gemini-web`` (the
mandatory sound+vision route), and triage_ref must reference the
recorded triage of every finding. Entries dated before the cutoff
verify exactly as before, as do markerless legacy records.

Triage receipt (audit 2026-11-22, item H): the triage_ref must
resolve to a real file (relative to the record's directory, or
to the repository root) holding a structured triage — per-finding
verdicts, mechanically recognisable by its ACCEPTED / REJECTED
lines. An entry sealed by the current tooling (it carries
``sealed_on``) must also store ``triage_sha256``, the SHA-256 of
that exact file, inside cold_review. When a stage artifact is
itself a JSON manifest that declares the delivered media's hash,
file_sha256 must equal that media hash, not the manifest's own
(audit finding 6).

Stills review (owner decision, 2026-11-23; early-detection
layer): a scene_sample or full_render entry dated on or after
``STILLS_REVIEW_CUTOFF`` must ALSO carry a structured
``stills_review`` record — {pack_ref, pack_sha256, routes,
triage_ref, muted_probe} — proving the stills pack (contact
sheets of every shot's probe stills, assembled by
tools/build_stills_pack.py) was cold-reviewed BEFORE the video
render: pack_sha256 must equal the SHA-256 of the pack file at
pack_ref (a changed shot list or still invalidates the pack),
routes must include ``gemini-web``, triage_ref follows the same
receipt rules as cold review, and muted_probe records one
reading per key-frame question ({questions, results:[{qid,
verdict, note?}]}), every mismatch carrying its triage note.
The stills review never replaces the cold review of the
rendered file (D13/F7); it moves discovery before the render.

Sample path (programme items (e)+(m), 2026-12-05): for
scene_sample entries dated on or after
``SAMPLE_WEB_REVIEW_REMOVED_FROM`` both web reviews above
stop binding at this stage — across E13+E14 the sample-stage
web reviews produced zero accepted defects; everything
frame-changing came from the owner, the deterministic checks
or the factual sweeps. The sample stage's review is the
deterministic pre-cut checks, the D16 factual pass and the
owner's viewing of the finished film; web review is kept for
the final film only (F7/F8 bind at full_render at every
date), and record_stage refuses a review kit for a new-era
scene_sample entry outright — the step is gone, not
optional. In the same era the D12 measurement consumes the
sample build's completion manifest (sample_windows.py is
the one window implementation the builder cuts by and this
seal recomputes from; build_samples.py publishes the set
atomically with the manifest last).

Factual review (root-fix batch 2, 2026-12-04; rule D16): the
cold-review skill's fresh-eyes factual viewer pass — an agent
that did not build the episode reads the finished sample
against the intent records (locked text, claim ledger, series
catalogue, production queue) and verifies every on-screen
date, figure, name and the EndCard promise — existed only as
skill prose, so nothing bound it to the stage record (the
prose-only sweep's row 3). A scene_sample entry of an episode
whose TOPIC entry is dated on or after
``FACTUAL_REVIEW_FROM`` must now carry a structured
``factual_review`` record — {file_sha256, routes, triage_ref}
— with the triage-resolution hash-binding mechanism: the
file hash must equal the delivered file's recorded hash, the
triage reference must resolve to the real structured triage
file, and entries sealed by the current tooling pin its
SHA-256 as ``triage_sha256``. The era keys to the TOPIC
entry's date, not the sample's: the obligation is a property
of the episode, so an episode begun before the rule exists
(E14 and earlier) is never retro-blocked, and one begun after
cannot shed the obligation by sealing its sample late or
early. A topic entry whose date cannot be parsed cannot
prove it predates the rule, so the gate applies (fail
closed).

Text-lock evidence (audit 2026-11-22, findings 7/14): a
text_lock entry dated on or after ``EVIDENCE_FROM`` must bind
its evidence files in ``evidence`` — the independent review
sheet and the claim ledger, each by path and SHA-256, plus the
reviewer's identity — and verification checks those files exist
and still match. Rule X5 is additionally machine-checked at
verify time: every verbatim quotation in the narration must
appear in the packet's source-side corpus (sources/, transcripts/,
source-map.md, the claim ledger, the research brief — never the
review sheet or the comparison, which quote the script itself).

Date governance (شورا decision, 2026-11-24; audit rounds 5–8,
R5-#12/#29): rule applicability keys to an entry's FIRST seal —
the moment the entry was first recorded. Entries sealed by the
current tooling store ``sealed_on`` as a full UTC timestamp at
first recording; re-recording a stage preserves the original
value, so a re-seal never moves an entry's governance date. The
declared ``date`` is a data field checked against the seal: a
declared date more than 24 hours earlier than the first seal is
refused at record and verify time unless the entry names an
exceptions-register row recording the backfill
(``backfill_register``). The receipt chain itself is checked
for ORDER (first seals non-decreasing along the stage chain)
and hash-linkage. Git commit dates are NOT a verdict input
(v2.11, Class DATE — the C-F5 git cross-check is deleted): a
packet's verdict is the same in a fresh import, an
epoch-timestamp clone and a .git-removed export.
Grandfathering: entries first sealed before the governance
cutoff (every E1–E8 entry; their seals are date-only, written by
the pre-governance tooling) keep the practice of their declared
date — applicability for them is keyed to ``date`` exactly as
before, so no sealed record changes meaning. The new-governance
checks (the na restriction, the D6 machine rule, the V1 journal
binding, the backfill refusal) bind only entries governed by a
first seal on or after the cutoff under the current tooling.
"""
import csv
import io
import re
import hashlib
import json
import os
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from episode_slug import episode_number_of_slug as _shared_episode_number_of_slug  # noqa: E402

# Injectable clock (v2.12, item 2): every wall-clock read in this
# module goes through _now()/_today(). Production always reads
# the real clock — the CLI exposes no clock control, and a
# caller-chosen seal is exactly what C2 (Batch 15) closed. Tests
# pin time through _set_clock_for_tests so fixtures stop
# comparing hard-coded historical dates against the wall clock
# (the failure that kept CI step 1 red from 2026-11-28).
_clock_override = None


def _now():
    if _clock_override is not None:
        return _clock_override()
    return datetime.now(timezone.utc)


def _today():
    return _now().date()


def _set_clock_for_tests(fn):
    """Pin the module clock (test support only).

    fn() must return an aware datetime; pass None to restore
    the real clock. Returns the previous override."""
    global _clock_override
    prev = _clock_override
    _clock_override = fn
    return prev

SCHEMA = 'timeledger.episode-state.v1'
STATE_NAME = 'episode-state.json'
STAGES = ('topic', 'comparison', 'text_lock', 'voice', 'scene_sample',
          'full_render', 'final_package')
PREVIOUS = {'comparison': 'topic', 'text_lock': 'comparison',
            'voice': 'text_lock', 'scene_sample': 'voice',
            'full_render': 'scene_sample', 'final_package': 'full_render'}
# Every stage with a previous stage is an explicit transition
# target (scatter-audit Batch B): comparison and scene_sample
# were missing, so verify_previous could not be called before
# starting them through the CLI even though PREVIOUS named
# their gates. One source: TRANSITIONS is PREVIOUS's keys in
# stage order.
TRANSITIONS = tuple(s for s in STAGES if s in PREVIOUS)
MAX_WALK = 6

RULES_MARKER = 'stage-rules.v1'
# Records created before this date are legacy (see the header);
# the date also hard-defines which markerless records may present
# a waiver at all (owner decision, 2026-11-22).
LEGACY_CUTOFF = '2026-11-20'
REGISTER_ENV = 'EPISODE_STATE_EXCEPTIONS_REGISTER'
# The marker file that alone keeps a record-less episode's gates
# inactive (audit 2026-11-22, finding 2): a JSON object with the
# episode name and the reason no state record exists.
LEGACY_MARKER = 'legacy-no-record.json'
# Voice cap (owner amendment, 2026-11-22): at most five planned
# main synthesis requests (pieces split at real breath points);
# proven-defect repairs are whole-piece regenerations counted
# separately in checks.repair_requests. Era-rule شورا decision
# (2026-12-02): this five-request ceiling is now the LEGACY tier
# — from SINGLE_TAKE_FROM the single-take rule binds instead
# (exactly one planned main); see SINGLE_TAKE_FROM below.
MAX_SYNTHESIS_REQUESTS = 5
# Machine-check binding dates, the RULE_EFFECTIVE_DATES pattern
# applied to the machine checks: the [K06] count check binds
# voice entries dated on or after this date. E6's voice entry
# (2026-11-20) ran under the per-section pipeline method its
# voice.md documents — ten section takes for the shipped flat
# master — before the record-field cap was consolidated; its
# truthful counts stay recorded as data (docs/DECISIONS.md,
# 2026-11-22 audit-fix entry).
MACHINE_RULE_EFFECTIVE_DATES = {('voice', 'V1'): '2026-11-21'}
# Programme item (k): the episode key for the same
# activations — a record carrying an episode identity is
# judged by this table, never the date table (the date
# remains the fallback for identity-less records). The
# V1 count check's first bound voice entry is E7's
# (2026-11-23); E6's (2026-11-20) predates the date too.
MACHINE_RULE_EFFECTIVE_FROM_EPISODE = {('voice', 'V1'): 7}
# An 'na' attestation is invalid for rules whose subject is a
# count, a duration or a measurement (audit 2026-11-22, item M):
# D6 (text-hold seconds) and D12 (sample count, durations,
# resolution). The ban binds entries dated on or after
# NA_FORBIDDEN_FROM; the E1 (2026-11-21) and E6 (2026-11-22)
# scene_sample D12 'na' entries are the documented grandfathered
# examples of the old practice.
NA_FORBIDDEN_RULES = frozenset({'D6', 'D12'})
NA_FORBIDDEN_FROM = '2026-11-23'
# Programme item (k): the episode key (E7's scene_sample
# is the first entry the date binds; E6's predates it).
NA_FORBIDDEN_FROM_EPISODE = 7
# Date governance (شورا decision, 2026-11-24): applicability of
# the post-E8 rules keys to an entry's FIRST seal. Entries first
# sealed before this date (all of E1–E8) are grandfathered under
# the practice of their declared date. A date-only sealed_on at
# exactly the cutoff is a legacy seal (written by the
# pre-governance tooling on its last day) and is grandfathered
# too; a full-timestamp seal at the cutoff is governed.
GOVERNANCE_CUTOFF = '2026-11-24'
# A declared date more than this far before the first seal is a
# backfill and needs a register row (شورا decision, 2026-11-24).
BACKFILL_TOLERANCE = timedelta(hours=24)
# Round 8 (re-attack 4, G-NEW): the furthest a register
# waiver's expiry may reach beyond the day the waiver is
# USED. The register's own rows run about a quarter (W1–W4,
# written late November 2026, expire 2027-02-20/27); an
# expiry further out is a permanent waiver in disguise — a
# row expiring 2027-06-01 waived a stale_config block in
# December 2026. A D6 waiver whose expiry lies beyond
# today + this horizon is inert: it waives nothing.
WAIVER_HORIZON = timedelta(days=90)
# The na restriction (شورا decision, 2026-11-24; R5-#6): for
# governed entries, 'na' is invalid for rules whose subject
# cannot be inapplicable — X1–X6 and P1–P7, the non-exemptible
# list whose source of truth is docs/STAGE_RULES.md (the
# enforcement notes name exactly these ranges; the drift test in
# scripts/test_episode_state.py parses that text and fails if
# this inventory drifts from it). For every other attestation
# rule, a governed 'na' must name an exceptions-register row in
# the attestation's 'register' field, like a waiver.
NA_NEVER_RULES = frozenset(
    {'X1', 'X2', 'X3', 'X4', 'X5', 'X6', 'X7',
     'P1', 'P2', 'P3', 'P4', 'P5', 'P6', 'P7'})
# D6 machine rule (شورا decision, 2026-11-24; R5-#8): from the
# governance cutoff, D6 leaves the scene_sample attestation set
# and is read from the preflight window-gate results bound into
# the stage record's artifact chain. Pre-cutoff entries keep D6
# as an attestation (the D12-na grandfather pattern).
D6_MACHINE_FROM = GOVERNANCE_CUTOFF
# D15 machine rule (owner ruling, 2026-11-24; post-E8 fix build
# W2): from the same governance cutoff, the asset-mix cap —
# text-page flat backing at or under 40% of runtime — is read
# from the asset_mix section of the same bound preflight record
# D6 reads. Pre-cutoff entries are grandfathered: D15 does not
# apply to them at all (E8's seal is never re-opened by it).
D15_MACHINE_FROM = GOVERNANCE_CUTOFF
D15_FLAT_CAP_PCT = 40.0
# D12 measurement (v2.12 item 6 remainder; شورا synthesis
# item 6 + the synthesis rule that measurable attestations
# are MEASURED, not declared): the rule text names three
# 20-second samples at 960x540, but E12's scene-sample
# record declared 1920x1080 and was marked done — the
# attestation measured nothing. From this date the
# samples half of D12 is a machine rule: the gate probes
# the samples file the record binds by hash and fails on
# any disagreement with the declaration. The date is the
# day after this build's landing day (2026-12-03):
# E13's scene_sample was sealed 2026-12-03 under the
# attestation form, owner-approved, before this check
# existed, and no sealed record is retro-failed;
# entries dated on/after 2026-12-04 are measured (the
# era keys on the declared production date — see
# _d12_is_machine). The 1080p-stills half
# of D12 is already measured by the stills/preflight
# machinery (D14).
D12_MEASUREMENT_FROM = '2026-12-04'
# Programme item (k): the episode key (E14's scene_sample,
# era date 2026-12-04, is the first measured entry; E13's,
# 2026-12-03, keeps the attestation form).
D12_MEASUREMENT_FROM_EPISODE = 14


_SAMPLE_WINDOWS = None


def _sample_windows():
    """The shared sample-window implementation
    (sample_windows.py, beside this module) — the ONE
    window calculation the sample builder cuts by and the
    D12 seal recomputes from (programme items (e)+(m),
    2026-12-05). Loaded lazily through the same file-path
    pattern as _deliverable_spec and cached. The D12
    sample-shape constants below DERIVE from it, so the
    seal and the builder can never carry two copies of
    the numbers."""
    global _SAMPLE_WINDOWS
    if _SAMPLE_WINDOWS is None:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            'sample_windows',
            Path(__file__).resolve().parent
            / 'sample_windows.py')
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _SAMPLE_WINDOWS = mod
    return _SAMPLE_WINDOWS


D12_SAMPLE_WIDTH = _sample_windows().SAMPLE_WIDTH
D12_SAMPLE_HEIGHT = _sample_windows().SAMPLE_HEIGHT
D12_SAMPLE_FPS = _sample_windows().SAMPLE_FPS
# The nominal total (three 20-second excerpts). Since
# 2026-12-06 the seal's expected total follows from the
# record's declared windows — the cue-snapped middle can
# run long (E15: 28.71 s, total 68.71 s) — and this
# constant is only the fallback for a record whose
# excerpts do not parse.
D12_SAMPLE_TOTAL_S = 60.0
D12_EXCERPT_S = _sample_windows().EXCERPT_S
# The sample path (programme items (e)+(m), 2026-12-05):
# from this date the scene_sample stage runs on the one
# sample path — the windows computed by sample_windows
# from the rule + the cue boundaries, the samples cut from
# the full mix, and the build publishing ONE completion
# manifest that review and seal consume. Two era lines
# hang on the date, both keyed like D12's (the declared
# production date, falling back to the first seal — when
# the samples were MADE, see _sample_era_date):
# - SAMPLE_WEB_REVIEW_REMOVED_FROM: the sample-stage web
#   review (D13's cold review of the samples file, D14's
#   stills-pack web review at this stage) no longer binds
#   scene_sample entries. Across E13+E14 the sample-stage
#   web reviews produced zero accepted defects; everything
#   frame-changing came from the owner, the deterministic
#   checks or the factual sweeps (synthesis §2m). Web
#   review is kept for the final film only (F7/F8 bind
#   exactly as before, at every date). The sample stage's
#   review is the deterministic pre-cut checks, the D16
#   factual pass and the owner's viewing of the finished
#   film.
# - SAMPLE_MANIFEST_FROM: the D12 measurement additionally
#   consumes the build's completion manifest (the
#   deliverable block names it by hash; the gate
#   recomputes the windows from the cue spans the manifest
#   records and binds the samples file to the manifest's
#   measured output).
# The date is the day after this build's landing day
# (2026-12-05), the D12_MEASUREMENT_FROM pattern: E14's
# scene_sample was sealed 2026-12-04 under the old path
# and no sealed record is retro-failed or re-judged.
SAMPLE_WEB_REVIEW_REMOVED_FROM = '2026-12-06'
SAMPLE_MANIFEST_FROM = '2026-12-06'
# Programme item (k): the episode key for both sample-path
# eras — E15 is the first episode produced on the one
# sample path; every earlier episode's samples were made
# under the old path (the latest, E14's, era date
# 2026-12-04, predates the date key too).
SAMPLE_WEB_REVIEW_REMOVED_FROM_EPISODE = 15
SAMPLE_MANIFEST_FROM_EPISODE = 15
# V1 journal binding (شورا decision, 2026-11-24; R3-(c)/R4-G/
# R5-#1+#2): governed voice entries bind checks.tts_journal
# {artifact, sha256} to the TTS adapter's machine-written
# journal (tts-journal.jsonl) and the gate validates the
# journal's contents against the recorded counts.
TTS_JOURNAL_FROM = GOVERNANCE_CUTOFF
# Single-take ceiling (era-rule شورا decision, 2026-12-02): a
# voice entry whose applicability date (_applicability_date) is
# on/after this date must carry exactly one planned main
# synthesis request — the owner's single-take rule, in force
# since Episode 11 (docs/DECISIONS.md, 2026-12-02). The date is
# E11's first seal (2026-11-29), the first governed voice seal:
# applicability keys governed entries to their first seal, so a
# declared date inside the BACKFILL_TOLERANCE window cannot pull
# a single-take-era entry back under the legacy ceiling. Every
# earlier bound entry — E7/E8 and the branch-held E9/E10/lab
# voice records, first sealed 2026-11-23…2026-11-25 — keeps the
# legacy MAX_SYNTHESIS_REQUESTS ceiling; entries the [K06] date
# does not bind keep no count check at all. Repairs stay counted
# separately at every tier.
SINGLE_TAKE_FROM = '2026-11-29'
# Programme item (k): the episode key — the date IS E11's
# first seal (see above), so the single-take era and
# episode 11 are the same boundary.
SINGLE_TAKE_FROM_EPISODE = 11
# Text-lock entries dated on or after this date must bind their
# evidence files (review sheet + claim ledger) by hash.
EVIDENCE_FROM = '2026-11-23'
# Programme item (k): the episode key (E7's text_lock is
# the first the date binds; E6's predates it).
EVIDENCE_FROM_EPISODE = 7
# Library release dates (v2.11, Class DATE): the facts about
# the library that era derivation keys on, recorded here in the
# seal tool — each date is the day that version's version-bump /
# release-record commit landed in this repository's history
# (2.4: 36ff31d; 2.5: 74e1b06; 2.6: 6627553; 2.7: 2148128;
# 2.8: 6ce6714; 2.9: 01c29d2; 2.10: a8f0e47). A check's era is
# the release that INTRODUCED it (its entry in the per-check
# wiring below), never a hand-typed date beside the check: the
# hand-typed proofing/X7 date '2026-11-26' sat one day after
# the v2.9 release that shipped both, and every lock sealed on
# the release day fell through the gap (harvest-9 item 15).
# The شورا DECISION cutoffs elsewhere in this file
# (GOVERNANCE_CUTOFF, LEGACY_CUTOFF, the review cutoffs,
# EVIDENCE_FROM, NA_FORBIDDEN_FROM) are policy facts, not
# release dates, and deliberately stay out of this table.
LIBRARY_RELEASES = {
    '2.4': '2026-11-24',
    '2.5': '2026-11-25',
    '2.6': '2026-11-25',
    '2.7': '2026-11-25',
    '2.8': '2026-11-25',
    '2.9': '2026-11-25',
    '2.10': '2026-11-25',
    '2.11': '2026-11-28',
}


def release_date(version):
    """The recorded release date of a library version."""
    return LIBRARY_RELEASES[version]


# Text-lock entries dated on or after this date are machine-
# proofed at record/verify (v2.9, item 17): the A4 proof
# (tools/proof_narration.py) runs on the bound narration.
# Earlier entries verify exactly as before — sealed
# narrations were never proofed and are not retro-failed.
# v2.11 (Class DATE): the proof was introduced in library
# 2.9, so the cutoff DERIVES from that release's date — a
# lock sealed on the release day binds the proof.
PROOF_FROM = release_date('2.9')
# Full_render entries first sealed on/after the v2.11
# release bind a final_gates PASS verdict for the exact
# deliverable hash (Batch 15, item A / R-B13-1): the
# deliverable gate's verdict travels with the seal, the
# same PROOF_FROM pattern — the cutoff derives from the
# release that shipped the rule, never a hand-typed date.
FINAL_GATES_FROM = release_date('2.11')
# The cold-review gate applies to scene_sample / full_render
# entries dated on or after this date (owner decision, 2026-11-22);
# earlier entries verify exactly as before.
COLD_REVIEW_CUTOFF = '2026-11-22'
# Programme item (k): the episode key (E6's scene_sample
# and full_render, 2026-11-22, are the first entries the
# date binds; E5's predate it).
COLD_REVIEW_FROM_EPISODE = 6
COLD_REVIEW_STAGES = ('scene_sample', 'full_render')
COLD_REVIEW_RULES = {'scene_sample': 'D13', 'full_render': 'F7',
                     'final_package': 'F7'}
COLD_REVIEW_ROUTE = 'gemini-web'
# Audit seals (owner order, 2026-12-10; findings 1 + 5a):
# from this episode the comparison seal machine-checks its
# typed transcript + comments artifacts (rule M1, see
# _comparison_evidence_errors) and the final_package seal
# machine-checks the F7 final cold-review evidence, as
# full_render already did. Episode-keyed only (programme
# item (k): no new date constants) — closed packets
# E11-E17 and every earlier entry are never re-judged
# under either check, and a record carrying no episode
# identity cannot prove it stands in this era.
AUDIT_SEAL_FROM_EPISODE = 18
# Comparison evidence floor (external verifier verdict,
# 2026-12-10, item 2): the E18 comparison seal passed on
# 1 of 5 selected competitors' transcripts + 6 comments
# in total — the audit-seal check demanded *a* typed
# transcript and *a* comments artifact, not coverage of
# the selected set. From this episode the floor is per
# selected competitor (see _comparison_floor_problems):
# every competitor the comparison entry names carries a
# typed, hash-bound transcript artifact or a recorded
# no-captions record, AND a comments artifact from the
# standing commentThreads route with its recorded count
# (zero recorded honestly as zero). E18 stands as sealed
# under the pre-floor check — its 1/5 + 6 recorded in
# docs/DECISIONS.md 2026-12-10, never re-judged; every
# earlier entry and an identity-less record are likewise
# exempt from the floor (the AUDIT_SEAL pattern).
COMPARISON_FLOOR_FROM_EPISODE = 19
# Gate-1 demand evidence (external verifier verdict,
# 2026-12-10, item 4; policy docs/DECISIONS.md 2026-12-10
# demand-evidence strengthening + docs/PRODUCTION-LINE.md):
# the demand policy was prose only — a topic could seal with
# no autocomplete / Trends / outlier artifact recorded. From
# this episode the topic seal machine-checks the three typed,
# dated, hash-bound artifacts (rule T6, see
# _demand_evidence_errors), or an exceptions-register row
# waiving T6 for this record's topic stage. Episode-keyed:
# E18 is in production under the prose policy and is
# exempt; every earlier entry is never re-judged. An
# identity-less record fails closed like the production
# line (Batch 2 item 6, _episode_era_binds).
DEMAND_EVIDENCE_FROM_EPISODE = 19
DEMAND_EVIDENCE_RULE = 'T6'
# Claim verification before text lock (owner rebuke,
# 2026-12-10; E18 B-3): the factual pass ran AFTER
# narration + scenes, so a wrong 1779 figure (narration
# "nearly as much again" vs ~$99M) forced re-lock,
# re-narration and re-render. X3 was attestation only.
# From this episode the text_lock seal machine-checks a
# completed claim-verification artifact bound to the
# locked narration bytes (rule X8, see
# _claim_verification_errors), or an exceptions-register
# row waiving X8 for this record's text_lock stage.
# Episode-keyed: E18 and every earlier entry are exempt
# and never re-judged. An identity-less record fails
# closed like the production line (Batch 2 item 6,
# _episode_era_binds).
CLAIM_VERIFICATION_FROM_EPISODE = 19
CLAIM_VERIFICATION_RULE = 'X8'
# Production line (owner order, 2026-12-10): ONE explicit
# step-by-step line, docs/PRODUCTION-LINE.md; no stage
# advances until its checklist is ticked complete. Before
# this, ticking was attestation presence (declared, not
# evidenced) plus prose checklists (the former per-video checklist)
# no seal read — every episode found a new defect class
# downstream (E18: a wrong figure caught only after
# narration + scenes + render). From this episode every
# stage entry carries line_checklist: exactly the items
# below for its stage, each either done with a hash-bound
# evidence artifact preserved in the packet, or waived on
# an exceptions-register row (rule 'LINE:<stage>:<item>').
# A missing, extra, unticked or unevidenced item refuses
# the seal — and because record/verify/previous-stage all
# run stage_rule_errors, an unticked stage also blocks
# recording the NEXT stage. E18 and earlier (numbered) are
# exempt and never re-judged. An identity-less record
# cannot prove it stands in the exempt era, so it FAILS
# closed (scatter-audit Batch B) — judged by its declared
# date: an entry declared before the line's adoption date
# is a pre-line legacy record (the closed E1/E3 ledger
# records, identity-less and dated 2026-11; the fixture
# chains likewise) and stays exempt — a backdated declared
# date already needs a BACKFILL register row at record
# time, so the exemption cannot be minted silently. A
# line-era or undatable identity-less entry is subject to
# the line and refuses without ticks.
LINE_CHECKLIST_FROM_EPISODE = 19
LINE_CHECKLIST_FROM_DATE = '2026-12-10'
# Verification round-2 Batch 3 (2026-12-11): the
# enforced line carries ONLY items with a tool
# producer or read-back artifact. Judgement items
# with no producer (content_gap, angle_hook,
# story_review, listening_check, seeding_shorts_plan)
# are advisory notes (LINE_ADVISORY_ITEMS), never
# ticks: an agent-authored receipt claiming a
# judgement was made is self-attestation, and no
# timeledger.line-* JSON is evidence any more.
LINE_CHECKLIST_ITEMS = {
    'topic': ('demand_evidence', 'catalogue_updated'),
    'comparison': ('competitor_transcripts_comments',
                   'titles_3', 'thumbnails_3'),
    'text_lock': ('claims_verified', 'quotes_verified'),
    'voice': ('single_take', 'alignment_checked'),
    'scene_sample': ('images_licences', 'scenes_built',
                     'sample_built', 'factual_pass'),
    'full_render': ('render_complete', 'final_checks',
                    'cold_review'),
    'final_package': ('owner_viewing_approval',
                      'publish_scheduled', 'studio_order'),
}
LINE_ADVISORY_ITEMS = {
    'comparison': ('content_gap', 'angle_hook'),
    'text_lock': ('story_review',),
    'voice': ('listening_check',),
    'final_package': ('seeding_shorts_plan',),
}
LINE_ADVISORY_REASONS = {
    'content_gap': 'gap/angle synthesis is judgement; '
                   'the competitor transcripts/comments '
                   'it reads are the enforced evidence',
    'angle_hook': 'angle and hook are creative '
                  'judgement with no tool producer',
    'story_review': 'story-craft review is judgement; '
                    'no producer verdict exists to bind',
    'listening_check': 'listening is a human/agent '
                       'judgement; alignment is the '
                       'enforced machine evidence',
    'seeding_shorts_plan': 'seeding/Shorts scheduling '
                           'is conditional channel '
                           'work with no per-episode '
                           'producer at seal time',
}
# The stills-review gate (owner decision, 2026-11-23) applies to
# scene_sample / full_render entries dated on or after this date;
# earlier entries verify exactly as before. The cutoff is the day
# after the decision: the E7 scene_sample in flight on 2026-11-23
# seals under D13 alone, and every later entry — E7's full_render
# included — carries the stills record.
STILLS_REVIEW_CUTOFF = '2026-11-24'

# The zoom-framing / EndCard root-fix bindings (gate repair
# E6, 2026-12-04): _d6_rootfix_errors compares the two layer
# verdicts and their receipt-tool hashes only when present,
# so a record with both halves stripped passed the seal
# untouched. For scene_sample entries whose applicability
# date falls on/after this date the bindings are MANDATORY:
# both layer verdicts present and PASS, both tool hashes
# present and current, and the endcard section's
# catalogue_sha256 equal to the canonical catalogue's
# (E3). Earlier entries keep the present-only behaviour —
# nothing retro-blocks a sealed record.
ROOTFIX_BINDING_FROM = '2026-12-05'
# Programme item (k): the episode key — E15 is the first
# episode whose scene_sample the bindings bind mandatorily
# (E14's, applicability 2026-12-04, predates the date too).
ROOTFIX_BINDING_FROM_EPISODE = 15
STILLS_REVIEW_STAGES = ('scene_sample', 'full_render')
STILLS_REVIEW_RULES = {'scene_sample': 'D14', 'full_render': 'F8'}
# The factual-review gate (root-fix batch 2, 2026-12-04; rule
# D16) applies to the scene_sample entry of an episode whose
# TOPIC entry is dated on or after this date. The fresh-eyes
# factual viewer pass became a required sub-step of the
# cold-review skill on 2026-12-04 (batch 1 of the root fix),
# and E14 — the episode in flight that day, its topic entry
# dated 2026-12-04 — is the episode the era protects, so the
# cutoff is the day after, exactly the STILLS_REVIEW_CUTOFF
# pattern (the E7 in-flight precedent). E15's topic, dated
# later, binds.
FACTUAL_REVIEW_FROM = '2026-12-05'
# Programme item (k): the episode key — E15's topic is
# the first the gate binds (E14's topic, 2026-12-04,
# predates the date too; it is the protected in-flight
# episode the comment above names).
FACTUAL_REVIEW_FROM_EPISODE = 15
FACTUAL_REVIEW_RULE = 'D16'
STILLS_REVIEW_ROUTE = 'gemini-web'
STILLS_PROBE_VERDICTS = ('match', 'mismatch')
# Machine-checked hard rules per stage (docs/STAGE_RULES.md ids).
# D6 joined scene_sample's machine set in the post-E8 fix build
# (شورا decision, 2026-11-24): it binds governed entries only;
# pre-cutoff entries keep D6 as an attestation (see
# _d6_machine_errors and the attestation assembly in
# stage_rule_errors). D15 joined in the same build (owner
# ruling, 2026-11-24): governed entries only, no attestation
# form at any date (see _d15_machine_errors). D12 joined in
# v2.12 item 6 (remainder): governed entries first sealed
# on/after D12_MEASUREMENT_FROM are measured; earlier
# entries keep D12 as an attestation (see
# _d12_machine_errors and the attestation assembly).
MACHINE_RULES = {'topic': ('T6',),
                 'text_lock': ('X8',),
                 'voice': ('V1',),
                 'scene_sample': ('D6', 'D12', 'D13', 'D14',
                                  'D15', 'D16'),
                 'full_render': ('F7', 'F8', 'F9')}
# The determinism gate (programme item (g), lib-2.17; rule
# F9) applies to full_render entries dated on or after this
# date: the join's normalised determinism spot-check must be
# recorded PASS in the render record's gate_outcomes with at
# least one probe compared. Earlier entries (E12–E14 sealed
# under the advisory R4-C accounting) verify exactly as
# before — the era keying mirrors render_chunks'
# DETERMINISM_BLOCKING_FROM.
DETERMINISM_GATE_FROM = '2026-12-06'
# Programme item (k): the episode key — E15 is the first
# episode whose full_render the gate binds (every earlier
# full_render entry predates the date too).
DETERMINISM_GATE_FROM_EPISODE = 15
# Attested hard rules per stage: every other hard rule of the stage.
# This table mirrors docs/STAGE_RULES.md exactly; the episode-state
# tests parse the document and fail if the two drift apart.
ATTESTATION_RULES = {
    'topic': ('T1', 'T2', 'T3', 'T4', 'T5'),
    'comparison': ('M1', 'M2', 'M3'),
    'text_lock': ('X1', 'X2', 'X3', 'X4', 'X5', 'X6', 'X7'),
    'voice': ('V2', 'V3', 'V4', 'V5', 'V6', 'V7'),
    'scene_sample': ('D1', 'D2', 'D3', 'D4', 'D5', 'D7', 'D8',
                     'D9', 'D10', 'D11'),
    'full_render': ('F1', 'F2', 'F3', 'F4', 'F5', 'F6'),
    'final_package': ('P1', 'P2', 'P3', 'P4', 'P5', 'P6', 'P7'),
}
# WS5 attestation deletions (2026-12-10): the rules
# whose fact a machine check already enforces — M3
# (previous-stage chain), X7 (_quote_plan_errors), F1
# (previous-stage + preflight binding), P1 (private-only
# insert + 16:00 slot), P2 (verify_channel), P3 (caption
# binding + read-back), P7 (English defaults by
# construction). From episode 18 their attestation line is
# deleted: not demanded, and refused if present (the D6
# pattern) — never keep both declaration and check.
# X5 and X7 era truth (Batch 4, 2026-12-11): their
# attestation stayed demanded at E18 (red-team landed 1 —
# the x5 conversion was shadow and did not decide until
# the flip, so deleting at E18 would have lost coverage);
# the flip has happened and from episode 19 both are
# line-covered (LINE_COVERED_ATTESTATION_RULES below),
# attestation refused if present. E18 keeps its form.
# Earlier entries keep the attestation form exactly as
# sealed. The other 37 stay: 12 pure-human (T1, T3, T4,
# M2, X6, V7, D1, D2, D3, D8, D10, F5 — the named human
# checklist) and 24 mixed with a human residue; deleting
# those on hope is refused (disposition record:
# docs/audit/migration-ws5-dispositions-2026-12-10.md).
CONVERTED_ATTESTATION_FROM_EPISODE = 18
# Verification round-2 Batch 1 (2026-12-11): M1's
# attestation deletion moves to episode 19. Batch C
# applied it from E18, but E18's comparison stage was
# already sealed WITH the M1 attestation (2026-12-10)
# before that deletion existed — main code then
# refused the open E18 record at comparison, retro-
# blocking a sealed stage under a rule written after
# it sealed. The per-competitor floor the deletion
# rests on also binds only from E19. Every other
# converted rule keeps the E18 deletion.
CONVERTED_ATTESTATION_FROM_EPISODE_BY_RULE = {
    ('comparison', 'M1'): 19,
}
CONVERTED_ATTESTATION_RULES = {
    # M1 joined 2026-12-10 (Batch C item 11); deletion
    # from episode 19 (see above).
    'comparison': ('M1', 'M3'),
    'text_lock': (),
    'full_render': ('F1',),
    'final_package': ('P1', 'P2', 'P3', 'P7'),
}
def converted_attestation_from_episode(stage, rule):
    """First episode whose attestation line for a
    converted rule is deleted (per-rule era; M1 = 19,
    the rest = CONVERTED_ATTESTATION_FROM_EPISODE)."""
    return CONVERTED_ATTESTATION_FROM_EPISODE_BY_RULE.get(
        (stage, rule), CONVERTED_ATTESTATION_FROM_EPISODE)


# Batch C item 11 (2026-12-10) + verification
# round-2 Batch 3 (2026-12-11): attestation deletion
# from episode 19. A rule whose fact a producer /
# line artifact carries is line-covered; every other
# former attestation rule is ADVISORY from E19 —
# judgement with no tool producer, recorded as a
# note, never a blocking tick. Zero [attestation]
# rules block at E19+: the attestation line is not
# demanded and is refused if present (the converted
# pattern), for line-covered and advisory rules
# alike. The three sets (converted / line-covered /
# advisory) partition ATTESTATION_RULES exactly;
# the docs tests pin STAGE_RULES
# [machine]/[line]/[advisory] tags against them.
LINE_COVERED_ATTESTATION_FROM_EPISODE = 19
LINE_COVERED_ATTESTATION_RULES = {
    # T2 claim ledger -> X8 ledger binding; T5
    # catalogue -> catalogue_updated catalogue
    # snapshot.
    'topic': ('T2', 'T5'),
    'comparison': (),
    # X3 claim mapping -> X8; X5/X7 quotes ->
    # quotes_verified quotes_plan + quote gates.
    'text_lock': ('X3', 'X5', 'X7'),
    # V2/V3 voice/style/route + V4 one-part plan ->
    # single_take tts-journal DISPATCH row
    # (model/voice/style exact, one main take);
    # V7 alignment -> alignment_checked sealed
    # narration-alignment artifact.
    'voice': ('V2', 'V3', 'V4', 'V7'),
    # D4 licences -> images_licences pool.json;
    # D9 EndCard next question -> scenes_built
    # preflight endcard layer.
    'scene_sample': ('D4', 'D9'),
    # F2/F3 render route/chunks -> render_complete
    # full-render record + run record; F6 moving
    # review -> cold_review triage (F7).
    'full_render': ('F2', 'F3', 'F6'),
    # P4 titles/thumbnails/Studio -> titles_3 +
    # thumbnails_3 files + studio_order API
    # read-back; P5 final checks + cold pass ->
    # final_checks run record + cold_review +
    # owner_viewing_approval.
    'final_package': ('P4', 'P5'),
}
ADVISORY_ATTESTATION_FROM_EPISODE = 19
ADVISORY_ATTESTATION_RULES = {
    'topic': ('T1', 'T3', 'T4'),
    'comparison': ('M2',),
    'text_lock': ('X1', 'X2', 'X4', 'X6'),
    'voice': ('V5', 'V6'),
    'scene_sample': ('D1', 'D2', 'D3', 'D5', 'D7',
                     'D8', 'D10', 'D11'),
    'full_render': ('F4', 'F5'),
    'final_package': ('P6',),
}
ADVISORY_ATTESTATION_REASONS = {
    'T1': 'topic quality/US-connection centrality is '
          'human judgement no producer records',
    'T3': 'input-origin labelling across all inputs; '
          'only competitor transcripts bind origin '
          'today (M1), the rest is judgement',
    'T4': 'entity-name fidelity/conflict gaps are '
          'research judgement, no producer field',
    'M2': 'comparison-as-content (content_gap) is '
          'judgement; transcripts/comments bind (M1)',
    'X1': 'story-craft review sheet is judgement '
          '(story_review advisory note)',
    'X2': 'fixing story-review FAILs is judgement '
          'with no producer verdict',
    'X4': 'duration plan binding has no producer; '
          'the locked script and take are the facts',
    'X6': 'story-format section shares have no '
          'producer or line item',
    'V5': 'listening check is judgement '
          '(listening_check advisory note); '
          'alignment binds mechanically',
    'V6': 'whole-take repair judgement is human; '
          'the repair-log binding is machine-checked '
          'when repairs occurred, the proof is not',
    'D1': 'hero-moment craft is design judgement',
    'D2': 'series motif craft judgement, no '
          'producer field proves it',
    'D3': 'map-flow treatment is design judgement',
    'D5': 'on-screen credit/AI-image rules are '
          'per-shot judgements pool.json does not '
          'carry',
    'D7': 'highlight/typography placement is judged '
          'on frames, no line producer records it',
    'D8': 'one-job-per-scene is design judgement',
    'D10': 'music covering the film: the music-bed '
           'check is advisory in the registry and '
           'no seal producer measures the bed span',
    'D11': 'cold-open/motion quality is design '
           'judgement',
    'F4': 'no-re-encode/determinism: F9 is advisory, '
          'so no blocking producer carries it',
    'F5': 'check-list governance under the lean '
          'contract has no per-episode producer',
    'P6': 'packs/releases are conditional work with '
          'no per-episode producer',
}
# Rules adopted after the stage-rules system already held sealed
# records: a rule listed here binds only stage entries recorded on
# or after its adoption date (judged on the entry's own date, like
# waivers). A rule absent here binds every rules-bound entry.
RULE_EFFECTIVE_DATES = {('text_lock', 'X6'): '2026-11-22',
                        # v2.11 (Class DATE): X7 was introduced
                        # in library 2.10 (lab F-QUOTE-1); its
                        # effective date DERIVES from that
                        # release's date, replacing the hand-typed
                        # '2026-11-26' that left the release day
                        # itself unbound (item 15). (2.9 and 2.10
                        # share a release date; the derivation
                        # still names the release that shipped
                        # the rule.)
                        ('text_lock', 'X7'): release_date('2.10'),
                        # D6-as-attestation binds only entries
                        # dated on or after the stage-rules
                        # checklist's own adoption (2026-11-20):
                        # an entry dated earlier predates the
                        # checklist entirely. (For governed
                        # entries D6 is a machine rule instead —
                        # see _d6_machine_errors.)
                        ('scene_sample', 'D6'): '2026-11-20',
                        # T5 (series-catalogue maintenance,
                        # 2026-12-04 root fix) binds only topic
                        # entries recorded on or after its
                        # adoption — sealed topic entries of
                        # E1-E14 predate the catalogue record
                        # and are not retro-failed for lacking
                        # the attestation.
                        ('topic', 'T5'): '2026-12-04'}
# Programme item (k): the episode keys for the same
# adoptions — a record carrying an episode identity is
# judged by this table, never the date table. Each value
# is the first episode the date binds, read off the sealed
# corpus: X6 — E7's text_lock (2026-11-23) is first, E6's
# (2026-11-20) predates; D6-as-attestation — E5's
# scene_sample (2026-11-20) is first, E4's (2026-11-19)
# predates; T5 — E14's topic (2026-12-04) is first, E13's
# (2026-12-02) predates. X7 is DELIBERATELY ABSENT: its
# date derives from the library release that shipped it
# (the Class DATE pattern, see the entry above), so it
# stays release-keyed at every episode.
RULE_EFFECTIVE_FROM_EPISODE = {('text_lock', 'X6'): 7,
                               ('scene_sample', 'D6'): 5,
                               ('topic', 'T5'): 14}


def _rule_binds(stage, rule, entry_date, ep_num=None):
    """Whether `rule` binds a stage entry recorded on `entry_date`.

    Rules without an adoption date bind every entry. For a dated
    rule, an unparseable entry date fails closed (the rule binds).
    Programme item (k): when the record carries an episode
    identity (`ep_num`) and the rule has an episode key, the
    EPISODE decides; the date remains the fallback for
    identity-less records, and for rules (X7) whose adoption
    is release-keyed by design.
    """
    since = RULE_EFFECTIVE_DATES.get((stage, rule))
    ep_since = RULE_EFFECTIVE_FROM_EPISODE.get((stage, rule))
    if since is None and ep_since is None:
        return True
    if ep_num is not None and ep_since is not None:
        return ep_num >= ep_since
    if since is None:
        return True
    if entry_date is None:
        return True
    return entry_date >= _parse_date(since)


def _episode_era_binds(ep_num, from_episode, entry):
    """Whether an episode-keyed check binds this entry.

    Numbered records: the episode decides (E18 and
    earlier exempt from the E19 checks, never
    re-judged). Identity-less records fail closed the
    same way the production line does (verification
    round-2 Batch 2, item 6 — X8/T6 used to exempt them
    outright, so stripping the episode identity minted
    an exemption): judged by declared date against the
    checks' adoption date, exempt only when provably
    pre-adoption (the closed identity-less legacy
    records); a line-era or undatable identity-less
    entry is subject to the check."""
    if ep_num is not None:
        return ep_num >= from_episode
    declared = _parse_date(entry.get('date')) \
        if isinstance(entry, dict) else None
    return declared is None or declared >= _parse_date(
        LINE_CHECKLIST_FROM_DATE)


def _digest(b):
    return hashlib.sha256(b).hexdigest()


def _encode(d):
    return (json.dumps(d, sort_keys=True, ensure_ascii=False, indent=2,
                        allow_nan=False) + '\n').encode()


def _seal(record):
    return _digest(_encode({k: v for k, v in record.items()
                             if k != 'state_sha256'}))


def _entry_digest(entry):
    """The chain digest of one stage entry exactly as stored."""
    return _digest(_encode(entry))


def _machine_rule_binds(stage, rule, entry_date, ep_num=None):
    """Whether a machine check binds a stage entry of `entry_date`.

    Same pattern as _rule_binds: a check listed in
    MACHINE_RULE_EFFECTIVE_DATES binds only entries dated on or
    after its adoption; an unparseable entry date fails closed.
    Programme item (k): the episode key decides whenever the
    record carries an episode identity and the check has one
    (MACHINE_RULE_EFFECTIVE_FROM_EPISODE).
    """
    since = MACHINE_RULE_EFFECTIVE_DATES.get((stage, rule))
    ep_since = MACHINE_RULE_EFFECTIVE_FROM_EPISODE.get((stage, rule))
    if since is None and ep_since is None:
        return True
    if ep_num is not None and ep_since is not None:
        return ep_num >= ep_since
    if since is None:
        return True
    if entry_date is None:
        return True
    return entry_date >= _parse_date(since)


def _chain_errors(record):
    """Predecessor-digest violations across the recorded chain.

    Only entries carrying ``sealed_on`` are chain-bound (they were
    sealed by tooling that writes ``prev_digest``); older entries
    are skipped over, so a new entry chains to the last entry
    actually recorded before it, whatever its age.
    """
    errors = []
    stages = record.get('stages', {})
    prev_entry = None
    for stage in STAGES:
        entry = stages.get(stage)
        if not isinstance(entry, dict):
            continue
        if 'sealed_on' in entry:
            want = (_entry_digest(prev_entry)
                    if prev_entry is not None else None)
            if entry.get('prev_digest') != want:
                errors.append(
                    "stage '" + stage + "' breaks the record chain: its "
                    'prev_digest does not match the preceding stage entry '
                    'as stored (audit 2026-11-22, finding 4)')
        prev_entry = entry
    return errors


def _date_errors(record):
    """Stage-date violations across the sealed chain (verify side).

    record_stage refuses a future or non-monotone stage date when
    an entry is written (audit 2026-11-22, finding 5); this is the
    same discipline read back at verify time, so a record forged
    by hand — re-sealed and re-chained, both unkeyed — cannot carry
    a date the writer would have refused. Only sealed entries are
    bound (the population _chain_errors binds); unsealed legacy
    entries are untouched.
    """
    errors = []
    stages = record.get('stages', {})
    prev_stage, prev_date = None, None
    for stage in STAGES:
        entry = stages.get(stage)
        if not isinstance(entry, dict) or 'sealed_on' not in entry:
            continue
        parsed = _parse_date(entry.get('date'))
        if parsed is None:
            continue
        if parsed > _today():
            errors.append(
                "stage '" + stage + "' date " + str(entry.get('date')) +
                ' is in the future — stage dates are never future '
                '(audit 2026-11-22, finding 5)')
        if prev_date is not None and parsed < prev_date:
            errors.append(
                "stage '" + stage + "' date " + str(entry.get('date')) +
                " precedes the previous sealed stage '" + prev_stage +
                "' date " + str(stages[prev_stage].get('date')) +
                ' — stage dates are monotone (audit 2026-11-22, '
                'finding 5)')
        prev_stage, prev_date = stage, parsed
    return errors


def _byte_source_note(entry):
    """A human pointer to the sealed bytes of an absent artifact."""
    src = entry.get('byte_source') if isinstance(entry, dict) else None
    if not isinstance(src, dict):
        return ''
    parts = [str(src.get(k)) for k in ('repo', 'tag', 'asset')
             if src.get(k)]
    return ('; the sealed bytes are recorded as byte_source (' +
            ', '.join(parts) + ') — fetch them there to verify')


def _json_media(base, entry):
    """Media declared by a JSON stage artifact, if any.

    Returns (media_sha256, media_relpath_or_None) when the artifact
    is a JSON manifest declaring the delivered media's hash (a
    top-level ``file_sha256``/``media_sha256``, or a ``deliverable``
    object's ``sha256``), else (None, None).
    """
    rel = entry.get('artifact') if isinstance(entry, dict) else None
    if not isinstance(rel, str) or not rel.endswith('.json'):
        return None, None
    try:
        data = json.loads(_artifact_path(base, rel).read_text(
            encoding='utf-8'))
    except (OSError, ValueError):
        return None, None
    if not isinstance(data, dict):
        return None, None
    media = data.get('file_sha256') or data.get('media_sha256')
    media_file = data.get('media_file') or data.get('file')
    if media is None and isinstance(data.get('deliverable'), dict):
        media = data['deliverable'].get('sha256')
        media_file = data['deliverable'].get('file') or media_file
    if not isinstance(media, str):
        return None, None
    return media, media_file if isinstance(media_file, str) else None


def load(path):
    path = Path(path)
    if not path.is_file() or path.is_symlink():
        raise ValueError('Episode state record missing or unsafe: ' + str(path))
    try:
        record = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        raise ValueError('Episode state record unreadable: ' + str(path) + ': ' + str(exc))
    if not isinstance(record, dict) or record.get('schema') != SCHEMA:
        raise ValueError('Unknown episode state schema: ' + str(path))
    if record.get('state_sha256') != _seal(record):
        raise ValueError('Episode state record has been altered since it was sealed: ' + str(path))
    return record


def _artifact_path(base, rel):
    if isinstance(rel, str) and Path(rel).is_absolute():
        # v2.12 item 6 (root fix; شورا Decision 1, 2026-12-02):
        # an absolute rel discards the base in (Path(base) /
        # rel), so a binding written on the sealing machine
        # resolved there and failed on every other machine —
        # seal-time and CI verdicts diverged by environment
        # (the E12 voice defect). Bindings are packet-relative,
        # full stop: an absolute rel is refused wherever it
        # points, including inside the base itself.
        raise ValueError(
            'Stage artifact path is absolute, not '
            'packet-relative: ' + rel)
    p = (Path(base) / rel).resolve()
    if not p.is_relative_to(Path(base).resolve()):
        raise ValueError('Stage artifact escapes the episode directory: ' + str(rel))
    return p


def stage_valid(record, base, stage):
    entry = record.get('stages', {}).get(stage)
    if not entry:
        return False
    p = _artifact_path(base, entry['artifact'])
    return p.is_file() and _digest(p.read_bytes()) == entry['sha256']


def rules_bound(record):
    return record.get('stage_rules') == RULES_MARKER


_BINDING_PATH_KEYS = ('artifact', 'repair_log', 'triage_ref',
                      'pack_ref', 'file', 'path')


def _absolute_binding_paths(structure, where=''):
    """Dotted locations of absolute-path binding values inside
    a caller-supplied record structure (v2.12 item 6, root fix).

    Bindings name packet files, so every path-shaped value in
    a checks / review structure must be packet-relative. The
    scan keys on the binding field names the record format
    uses ('artifact', 'repair_log', '*_ref', 'file', 'path'),
    so free-text values are never mistaken for paths."""
    found = []
    if isinstance(structure, dict):
        for key, value in structure.items():
            here = where + '.' + str(key) if where else str(key)
            if isinstance(value, str) \
                    and (key in _BINDING_PATH_KEYS
                         or str(key).endswith('_ref')
                         or str(key).endswith('_path')) \
                    and Path(value).is_absolute():
                found.append(here + ' = ' + value)
            else:
                found.extend(_absolute_binding_paths(value, here))
    elif isinstance(structure, list):
        for i, value in enumerate(structure):
            found.extend(_absolute_binding_paths(
                value, where + '[' + str(i) + ']'))
    return found


def _parse_date(value):
    # Round 7 (re-attack NV-1/NV-2): a date VALUE is a
    # date however it arrives — a datetime.date /
    # datetime.datetime instance carries the same day
    # as its ISO string, and reading it as undatable
    # made every era test downstream judge a phantom
    # absence (the record_stage marking era read its
    # date through a name that resolved to this
    # module's imported `date` class and so detected
    # no era at all for identity-less records).
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if not isinstance(value, str):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def _first_seal(entry):
    """An entry's first-seal moment, or None.

    Returns (moment, is_timestamp): ``sealed_on`` written by the
    current tooling is a full UTC timestamp; legacy seals are
    date-only and read as midnight at the start of that date.
    An unparseable seal yields (None, False) — callers fail
    closed where the seal governs.
    """
    raw = entry.get('sealed_on') if isinstance(entry, dict) else None
    if not isinstance(raw, str) or not raw.strip():
        return None, False
    text = raw.strip()
    try:
        moment = datetime.fromisoformat(text.replace('Z', '+00:00'))
    except ValueError:
        return None, False
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return moment, ('T' in text)


def _applicability_date(entry):
    """The date rule applicability keys to for `entry`.

    Governed entries (first seal on/after GOVERNANCE_CUTOFF
    under the current tooling) key to their first seal;
    grandfathered entries keep the practice of their declared
    date, falling back to the seal date when no declared date
    parses (شورا decision, 2026-11-24).
    """
    moment, is_timestamp = _first_seal(entry)
    if moment is not None and _is_governed(entry):
        return moment.date()
    declared = _parse_date(entry.get('date'))
    if declared is not None:
        return declared
    return moment.date() if moment is not None else None


def _is_governed(entry):
    """Whether the post-E8 governance rules bind `entry`.

    True when the entry's first seal is on/after
    GOVERNANCE_CUTOFF under the current tooling (a full
    timestamp), or the seal/declared date is after the cutoff.
    A date-only seal exactly at the cutoff is a legacy seal and
    is grandfathered; an entry with no parseable seal and no
    declared date cannot prove it predates governance, so it is
    governed (fail closed).

    v2.11 Batch 17 (B17-11b; red-team S-6/DuckA-F6): a FULL
    TIMESTAMP seal dated BEFORE the cutoff is governed too.
    The timestamp seal format postdates the cutoff — every
    shipped pre-cutoff seal (E1–E8) is date-only — so a
    timestamp predating the cutoff is self-contradictory: it
    can only have been minted by the current tooling on a
    backdated clock, and a clock-minted "legacy" episode sheds
    the whole governed regime under the old reading. Era from
    content and format, never from the stamp's date alone.
    Date-only pre-cutoff seals stay grandfathered (the honest
    shipped shape), and the date-only at-cutoff carve-out is
    unchanged.
    """
    moment, is_timestamp = _first_seal(entry)
    cutoff = _parse_date(GOVERNANCE_CUTOFF)
    if moment is not None:
        if moment.date() > cutoff:
            return True
        if moment.date() == cutoff:
            return is_timestamp
        return is_timestamp
    declared = _parse_date(entry.get('date'))
    if declared is not None:
        return declared > cutoff
    return True


def _backfill_errors(stage, entry, record_path=None):
    """The declared-date-vs-first-seal check (governed entries).

    A declared date more than 24 hours earlier than the first
    seal is a backfill: refused unless the entry names an
    exceptions-register row recording it in
    ``backfill_register`` (the row must exist and be unexpired
    on the seal date). Grandfathered entries are untouched.

    v2.11 Batch 17 (B17-2a): the row's applicability — rule,
    record path, stage scope, expiry — is judged by the one
    authority, _applicable_rows; the backfill check previously
    verified existence and expiry only, so one eternal
    cross-episode row excused any backfill (red-team Opus
    F1/F2, executed).
    """
    if not _is_governed(entry):
        # Batch 16 (Class S, verify-d D3): _is_governed
        # grandfathers a DATE-ONLY first seal exactly at
        # the cutoff because E7/E8's honest seals carry
        # that shape — but the same shape with a declared
        # date years earlier is a backfill the cutoff-day
        # grandfathering was never meant to cover. The
        # comparison costs the honest entries nothing
        # (their declared dates match their seals), so it
        # runs for the date-only at-cutoff shape too. (The
        # governance flag itself is NOT flipped: E7/E8's
        # entries must not re-open.)
        moment0, is_ts0 = _first_seal(entry)
        cutoff = _parse_date(GOVERNANCE_CUTOFF)
        if not (moment0 is not None and not is_ts0
                and moment0.date() == cutoff):
            return []
    moment, _ts = _first_seal(entry)
    declared = _parse_date(entry.get('date'))
    if moment is None or declared is None:
        # v2.11 (Class M1, F-04): a governed entry whose dates
        # cannot be parsed gives the backfill check nothing to
        # run on — that is INCOMPLETE, not a pass. (An
        # unparseable date elsewhere already fails closed; here
        # the check itself must say so.)
        cr = _check_runner()
        if declared is None:
            return [cr.incomplete_marker(
                "stage '" + stage + "' declared date "
                + repr(entry.get('date')) + ' is unparseable, '
                'so the backfill check could not run '
                '(v2.11, Class M1, F-04)')]
        return [cr.incomplete_marker(
            "stage '" + stage + "' carries no first-seal "
            'timestamp, so the backfill check could not run '
            '(v2.11, Class M1, F-04)')]
    # The declared date is a day, not an instant: measure from
    # the END of that day, so a declared date one day before the
    # seal is always inside the tolerance and two days before is
    # always a backfill.
    declared_moment = datetime(declared.year, declared.month,
                               declared.day, tzinfo=timezone.utc) \
        + timedelta(hours=24)
    if moment - declared_moment <= BACKFILL_TOLERANCE:
        return []
    wid = entry.get('backfill_register')
    label = ("stage '" + stage + "' date " + str(entry.get('date')) +
             ' is more than 24 hours earlier than its first seal ' +
             str(entry.get('sealed_on')) + ' — a backfilled date is '
             'refused unless a row of the exceptions register '
             'records the backfill (شورا decision, 2026-11-24)')
    if not isinstance(wid, str) or not wid.strip():
        return [label + "; the entry names no row in "
                "'backfill_register'"]
    row, problems, errors = _applicable_rows(
        wid, 'BACKFILL', record_path, stage, moment.date())
    if errors:
        return [label + '; the exceptions register is defective: ' +
                '; '.join(errors)]
    if row is None:
        return [label + '; register row ' + wid +
                ' does not exist in the exceptions register']
    if 'rule' in problems:
        return [label + '; register row ' + wid + ' covers rule ' +
                str(row.get('rule')) + ', not BACKFILL']
    if 'no_record_path' in problems:
        return [label + '; register row ' + wid + ' cannot be '
                "verified without the record's path — a backfill "
                'claim checked without a record path fails '
                'closed (v2.11 Batch 17, B17-2)']
    row_path, row_stage = _row_path_stage(row.get('path'))
    if 'stage' in problems:
        return [label + '; register row ' + wid + ' is scoped '
                'to the ' + str(row_stage) + ' stage only, not ' +
                stage + ' (v2.11 Batch 17, B17-2)']
    if 'path' in problems:
        return [label + '; register row ' + wid + ' names ' +
                row_path + ', not this record (' +
                str(_record_relpath(record_path)) +
                ') — a register row excuses only the record it '
                'names (v2.11 Batch 17, B17-2)']
    if 'expiry' in problems:
        return [label + '; register row ' + wid + ' expired ' +
                str(row.get('expires')) + ', before the first seal']
    return []


def _receipt_chain_errors(record):
    """Receipt-chain order consistency (v2.11, Class DATE).

    This replaces the deleted C-F5 git cross-check. Git commit
    dates were a verdict input until this batch: a packet
    imported into a fresh repository (every commit younger
    than the seals it carries — the history-rewritten shape)
    failed seals that were honestly made, and an exported
    packet's verdict depended on the clone it sat in. Git is
    not a clock the seal answers to. C-F5's question — was
    this seal backfilled? — is asked of the receipt chain
    instead: the chain is trusted for ORDER and hash-linkage
    ONLY (hash-linkage is _chain_errors), never for
    timestamps as wall-clock truth.

    The order check: first seals must be non-decreasing along
    the stage order among chain-bound entries (entries
    carrying ``sealed_on``), compared at the granularity the
    seals carry — a date-only seal compares as its date, a
    timestamp as its instant. A later stage sealed before an
    earlier one is a chain the writer could not have produced.
    """
    errors = []
    stages = record.get('stages', {})
    if not isinstance(stages, dict):
        return errors
    prev_stage, prev_moment, prev_ts = None, None, False
    for stage in STAGES:
        entry = stages.get(stage)
        if not isinstance(entry, dict) or 'sealed_on' not in entry:
            continue
        moment, is_ts = _first_seal(entry)
        if moment is None:
            continue
        if prev_moment is not None:
            if prev_ts and is_ts:
                out_of_order = moment < prev_moment
            else:
                out_of_order = moment.date() < prev_moment.date()
            if out_of_order:
                errors.append(
                    "stage '" + stage + "' breaks the receipt "
                    'chain order: its first seal '
                    + str(entry.get('sealed_on')) + ' precedes '
                    "stage '" + prev_stage + "' first seal "
                    + str(stages[prev_stage].get('sealed_on'))
                    + ' — first seals are non-decreasing along '
                    'the stage chain; the chain is trusted for '
                    'order and hash-linkage only, never for '
                    'timestamps (v2.11, Class DATE)')
        prev_stage, prev_moment, prev_ts = stage, moment, is_ts
    return errors


TEST_SENTINEL_ENV = 'EPISODE_STATE_TEST_SENTINEL'


def _register_path():
    # v2.9 (harvest-7 audit-5 C-F7): the environment override
    # silently swapped the waiver register — a foreign
    # register waived D15 at a flat 77% with no record of
    # which register was used. The override is honoured ONLY
    # with the test sentinel also set (the test suites'
    # fixture registers), and _seal_diff records the register
    # path + hash that governed each seal.
    override = os.environ.get(REGISTER_ENV)
    if override and os.environ.get(TEST_SENTINEL_ENV):
        return Path(override)
    return (Path(__file__).resolve().parents[4] / 'docs'
            / 'exceptions-register.json')


def _load_register():
    """The exceptions register, structurally validated.

    Returns (rows_by_id, errors). The register is a gate file: a
    malformed row must fail closed, never silently weaken a
    waiver check, so every structural defect is an error.
    """
    path = _register_path()
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        return None, ['the exceptions register is unreadable: ' +
                      str(path) + ': ' + str(exc)]
    rows = data.get('exceptions') if isinstance(data, dict) else None
    if not isinstance(rows, list):
        return None, ['the exceptions register holds no exceptions list: ' +
                      str(path)]
    errors = []
    by_id = {}
    groups = {}
    for row in rows:
        if not isinstance(row, dict):
            errors.append('exceptions register row is not an object: ' +
                          json.dumps(row, ensure_ascii=False, sort_keys=True))
            continue
        rid = row.get('id')
        label = rid if isinstance(rid, str) and rid else '<no id>'
        for field in ('id', 'rule', 'path', 'reason', 'owner'):
            value = row.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append('exceptions register row ' + label +
                              ' has an empty ' + field +
                              ' (no owner, no waiver)')
        if _parse_date(row.get('expires')) is None:
            errors.append('exceptions register row ' + label +
                          ' has a missing or unparseable expires' +
                          ' (no expiry, no waiver)')
        if isinstance(rid, str) and rid:
            if rid in by_id:
                errors.append('exceptions register id ' + rid +
                              ' is duplicated')
            by_id[rid] = row
        key = (row.get('rule'), row.get('path'))
        groups[key] = groups.get(key, 0) + 1
    for (rule, path), count in sorted(groups.items(), key=str):
        if count > 2:
            errors.append(
                'exceptions register holds ' + str(count) + ' rows for rule ' +
                str(rule) + ' at ' + str(path) + '; at most one renewal row ' +
                'per (rule, path) — fix the underlying item instead')
    return by_id, errors


def _record_relpath(record_path):
    """The record's path relative to the repository root, or None.

    The register's rows name records by their repository-relative
    path; the root is where the register itself lives
    (<root>/docs/exceptions-register.json).
    """
    if record_path is None:
        return None
    root = _register_path().resolve().parents[1]
    try:
        return Path(record_path).resolve().relative_to(root).as_posix()
    except ValueError:
        return None


# ------------------------------------------------------------------
# Closed packets (architecture-audit synthesis, 2026-12-03;
# migration step 2; docs/DECISIONS.md). A published episode's
# packet is CLOSED: its stages are verified against their
# recorded artifact hashes ONLY — never re-judged against the
# gate code on disk today. Before this change, any edit to a
# gate tool re-opened every sealed packet (the D6 staleness
# wall: E11/E12 scene_sample BLOCKED after the lab-fix Stage 1
# edit to still_preflight.py — CI red with no defect in either
# film), and each such edit demanded a new waiver row to keep
# history true (the register's W5/W7 staleness rows, retired
# with this change). Tool evolution now triggers regression
# tests for current production, not waivers for closed
# packets.
#
# The closed set is named in docs/ledger/closed-packets.json:
# a plain list of repository-relative record paths, extended
# when a packet closes. A record not listed is OPEN and keeps
# the full check set. Absence of the list means nothing is
# closed (the pre-migration behaviour); a malformed list is a
# structural error that fails every check loudly rather than
# silently changing any verdict.
#
# Batch 4 (2026-12-11): listing a packet is not proof. The
# real list is validated on every read
# (closed_packet_proof_errors): each entry must be an
# episode packet record whose seal chain verifies (record
# seal hash, predecessor chain, receipt-chain order) AND
# whose episode carries a publication record in
# docs/series-catalogue.json (published with a video_id, or
# scheduled with a publish_date — E16/E17 closed while
# scheduled). An in-production or unrecorded episode, a
# missing/tampered record, or a path outside the packet
# shape fails every check loudly; hand-editing the list
# alone closes nothing. The test-sentinel override list is
# exempt from proof (fixture copies are not episodes); it
# is honoured only with the sentinel, never in production.
# ------------------------------------------------------------------

CLOSED_PACKETS_ENV = 'EPISODE_STATE_CLOSED_PACKETS'


def _closed_packets_path():
    # Same override discipline as the exceptions register
    # (v2.9, C-F7): the environment override is honoured ONLY
    # with the test sentinel set, so a stray variable can
    # never re-scope which packets are closed in production.
    override = os.environ.get(CLOSED_PACKETS_ENV)
    if override and os.environ.get(TEST_SENTINEL_ENV):
        return Path(override)
    return (Path(__file__).resolve().parents[4] / 'docs'
            / 'ledger' / 'closed-packets.json')


_CLOSED_PACKET_RE = re.compile(
    r'^docs/ledger/task/e(\d+)-[^/]+/episode-state\.json$')

_CLOSED_PROOF_CACHE = {}


def closed_packet_proof_errors(rows, root=None, catalogue=None):
    """Proof errors for a proposed closed-packet list.

    Every row must name an episode packet record
    (docs/ledger/task/e<N>-.../episode-state.json) that
    exists under `root`, whose seal chain verifies (load()
    record seal, _chain_errors, _receipt_chain_errors), and
    whose episode N carries a publication record in the
    series catalogue: published with a video_id, or
    scheduled with a publish_date. Anything else — an
    in-production episode, a missing or tampered record, a
    foreign path — is an error, so appending a path to
    closed-packets.json by hand closes nothing (Batch 4).
    """
    root = (Path(root) if root is not None else
            Path(__file__).resolve().parents[4])
    if catalogue is None:
        cat_path = root / 'docs' / 'series-catalogue.json'
        try:
            catalogue = json.loads(
                cat_path.read_text(encoding='utf-8'))
        except (OSError, ValueError) as exc:
            return ['the series catalogue is unreadable, so no '
                    'closed packet can prove publication: ' +
                    str(cat_path) + ': ' + str(exc)]
    published = {}
    for entry in catalogue.get('published') or []:
        if isinstance(entry, dict) and entry.get('video_id'):
            published[entry.get('n')] = entry
    scheduled = {}
    for entry in catalogue.get('scheduled') or []:
        if isinstance(entry, dict) and entry.get('publish_date'):
            scheduled[entry.get('n')] = entry
    errors = []
    for row in rows:
        m = _CLOSED_PACKET_RE.match(row)
        if not m:
            errors.append(
                'closed packet ' + row + ' is not an episode '
                'packet record path '
                '(docs/ledger/task/e<N>-.../episode-state.json)')
            continue
        n = int(m.group(1))
        if n not in published and n not in scheduled:
            errors.append(
                'closed packet ' + row + ' has no publication '
                'record: episode ' + str(n) + ' is neither '
                'published (with video_id) nor scheduled '
                '(with publish_date) in '
                'docs/series-catalogue.json')
            continue
        record_path = root / row
        try:
            record = load(record_path)
        except ValueError as exc:
            errors.append(
                'closed packet ' + row + ' seal does not '
                'verify: ' + str(exc))
            continue
        stages = record.get('stages')
        if not isinstance(stages, dict) or not stages:
            errors.append(
                'closed packet ' + row + ' carries no sealed '
                'stages')
            continue
        episode = record.get('episode')
        if isinstance(episode, str) and episode.strip():
            em = re.match(r'^e(\d+)(?:-|$)', episode.strip())
            if not em or int(em.group(1)) != n:
                errors.append(
                    'closed packet ' + row + ' episode identity '
                    + repr(episode) + ' does not match episode '
                    + str(n))
                continue
        for err in (_chain_errors(record) +
                    _receipt_chain_errors(record)):
            errors.append(
                'closed packet ' + row + ' seal chain: ' + err)
    return errors


def _closed_packet_paths():
    """The closed-packet set: (frozenset of repository-relative
    record paths, errors). A missing list is the empty set with
    no error — nothing is closed until a packet is listed.
    The real list must also prove itself
    (closed_packet_proof_errors); the test-sentinel override
    list is exempt (fixture copies are not episodes)."""
    path = _closed_packets_path()
    if not path.is_file():
        return frozenset(), []
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        return None, ['the closed-packets list is unreadable: ' +
                      str(path) + ': ' + str(exc)]
    rows = data.get('closed') if isinstance(data, dict) else None
    if not isinstance(rows, list) \
            or not all(isinstance(r, str) and r.strip()
                       for r in rows):
        return None, ['the closed-packets list holds no valid '
                      '"closed" path list: ' + str(path)]
    if len(set(rows)) != len(rows):
        return None, ['the closed-packets list names a record '
                      'path twice: ' + str(path)]
    override = os.environ.get(CLOSED_PACKETS_ENV)
    if not (override and os.environ.get(TEST_SENTINEL_ENV)):
        # Real list: proof, cached on the list + catalogue +
        # record file stamps so the ledger sweep does not
        # re-verify fourteen seals per stage check.
        root = Path(__file__).resolve().parents[4]
        stamps = []
        for cand in [path, root / 'docs' /
                     'series-catalogue.json'] + \
                [root / r for r in rows]:
            try:
                st = cand.stat()
                stamps.append((str(cand), st.st_mtime_ns,
                               st.st_size))
            except OSError:
                stamps.append((str(cand), None, None))
        key = tuple(stamps)
        if key not in _CLOSED_PROOF_CACHE:
            _CLOSED_PROOF_CACHE.clear()
            _CLOSED_PROOF_CACHE[key] = \
                closed_packet_proof_errors(rows, root=root)
        proof = _CLOSED_PROOF_CACHE[key]
        if proof:
            return None, list(proof)
    return frozenset(rows), []


def _is_closed_packet(record_path):
    """Whether the record at `record_path` is a closed packet.

    Identity is the record's repository-relative path (the
    _record_relpath anchoring the register uses). A record
    outside the repository, an absent record path, or an
    unreadable list all answer False — fail toward the full
    check set, never away from it.
    """
    rel = _record_relpath(record_path)
    if rel is None:
        return False
    closed, errors = _closed_packet_paths()
    if errors or closed is None:
        return False
    return rel in closed


def _row_path_stage(raw):
    """Split a register row's path field into (path, stage).

    The path may carry a trailing "(<stage> stage only)"
    suffix — the register's own stage-scoping syntax. Returns
    (path, None) when the row names no stage.
    """
    text = raw if isinstance(raw, str) else ''
    scoped = re.match(r'^(.*?)\s*\((\w+) stage only\)\s*$', text)
    if scoped:
        return scoped.group(1), scoped.group(2)
    return text, None


def _applicable_rows(row_id, rule, record_path, stage, on_date):
    """Whether a named register row applies — THE authority.

    v2.11 Batch 17 (B17-2a; red-team Opus F1/F2, Gemini S-5):
    register applicability used to be three near-copies — the
    waiver checked rule, record path, stage scope and expiry;
    the 'na' check verified rule and expiry only; the backfill
    check verified existence and expiry only — so one eternal,
    cross-episode, cross-rule row excused a backfill in the
    executed construction. Every consumer now asks here
    (INV-2: one authority per quantity), and a row applies
    only when ALL of these hold:

    - the row exists (the register itself structurally
      requires a parseable ``expires`` on every row — no
      expiry, no waiver — so an eternal row cannot be
      minted through the register's own validation);
    - its rule equals the claimed rule;
    - its path (minus an optional "(<stage> stage only)"
      suffix) equals the record's register-relative path;
    - when the row names a stage, it equals this stage;
    - ``on_date`` is on or before the row's expiry.

    Scoping runs identically under the test override (v2.6,
    red-team C4): a claim checked without a record path fails
    closed. Returns (row, problems, register_errors): ``row``
    is the register dict or None; ``problems`` is a list of
    neutral kinds from {'missing', 'rule', 'no_record_path',
    'path', 'stage', 'no_date', 'expiry'} — consumers render
    their own messages from the kinds, so each consumer's
    wording (and its suite) is unchanged; ``register_errors``
    carries _load_register's structural errors verbatim.
    """
    by_id, errors = _load_register()
    if errors:
        return None, ['register'], errors
    row = by_id.get(row_id)
    if row is None:
        return None, ['missing'], []
    problems = []
    if row.get('rule') != rule:
        problems.append('rule')
    if record_path is None:
        problems.append('no_record_path')
    else:
        relpath = _record_relpath(record_path)
        row_path, row_stage = _row_path_stage(row.get('path'))
        if relpath is None or row_path != relpath:
            problems.append('path')
        if row_stage is not None and row_stage != stage:
            problems.append('stage')
    if on_date is None:
        problems.append('no_date')
    else:
        expires = _parse_date(row.get('expires'))
        if expires is None or expires < on_date:
            problems.append('expiry')
    return row, problems, []


def _waiver_errors(stage, rule, item, entry, record_path=None):
    """A 'waived' attestation stands only on a matching register row.

    The row must cover the same rule, be unexpired on the entry's
    own date, and name THIS record (and this stage, where the
    row is stage-scoped). A waiver borrowed from another
    episode's row does not stand (audit 2026-11-22, finding 5).

    Scoping depends ONLY on the register row, the record path
    and the stage — never on environment state (v2.6, red-team
    C4): before v2.6 the whole scoping block was guarded by
    ``not os.environ.get(REGISTER_ENV)``, so merely having the
    override set — even pointing at the REAL register —
    dissolved every row's record and stage scope, and a caller
    without a record path skipped scoping too. The override
    still selects WHICH register file is read (the test suite's
    fixture registers name their fixture records by their true
    relative paths, so scoping runs identically there); it no
    longer decides WHETHER scoping runs. A waiver claim checked
    without a record path fails closed.
    """
    wid = item.get('waiver')
    if not isinstance(wid, str) or not wid.strip():
        return ["stage '" + stage + "' attestation " + rule +
                " is 'waived' without naming an exceptions register row" +
                " ('waiver': <row id>)"]
    # v2.11 Batch 17 (B17-2a): applicability is judged by the
    # one authority, _applicable_rows; this consumer only
    # renders its own messages from the problem kinds.
    row, problems, errors = _applicable_rows(
        wid, rule, record_path, stage, _applicability_date(entry))
    if errors:
        return ["stage '" + stage + "' attestation " + rule + ' claims waiver ' +
                wid + ' but the exceptions register is defective: ' +
                '; '.join(errors)]
    if row is None:
        return ["stage '" + stage + "' attestation " + rule + ' claims waiver ' +
                wid + ', which has no row in the exceptions register' +
                ' (docs/exceptions-register.json)']
    out = []
    if 'rule' in problems:
        out.append("stage '" + stage + "' attestation " + rule + ' claims waiver ' +
                   wid + ', which covers rule ' + str(row.get('rule')) +
                   ', not ' + rule)
    if 'no_record_path' in problems:
        out.append(
            "stage '" + stage + "' attestation " + rule + ' claims waiver ' +
            wid + ' but the check was invoked without the record\'s '
            'path, so the waiver\'s record and stage scoping cannot '
            'be established — a waiver claim without a record path '
            'fails closed (v2.6, red-team C4)')
    else:
        relpath = _record_relpath(record_path)
        row_path, row_stage = _row_path_stage(row.get('path'))
        if 'stage' in problems:
            out.append(
                "stage '" + stage + "' attestation " + rule +
                ' claims waiver ' + wid + ', which is scoped to the ' +
                str(row_stage) + ' stage only, not ' + stage)
        if 'path' in problems:
            out.append(
                "stage '" + stage + "' attestation " + rule + ' claims waiver ' +
                wid + ', whose register row names ' + row_path +
                ', not this record (' + str(relpath) +
                ') — a waiver stands only on its own record')
    if 'no_date' in problems:
        out.append("stage '" + stage + "' attestation " + rule + ' claims waiver ' +
                   wid + ' but the stage entry carries no parseable date' +
                   " to test the waiver's expiry against")
    elif 'expiry' in problems:
        out.append("stage '" + stage + "' attestation " + rule + ' claims waiver ' +
                   wid + ', which expired ' + row['expires'] +
                   ", before the stage entry's date " + str(entry.get('date')) +
                   ' — an expired waiver is a red check, not a historical note')
    return out


def _uses_waiver(entry):
    got = entry.get('attestations') if isinstance(entry, dict) else None
    if isinstance(got, list):
        for item in got:
            if isinstance(item, dict) and item.get('status') == 'waived':
                return True
    return False


def _resolve_triage(base, triage):
    """Resolve a cold_review triage_ref to an existing file.

    The reference is read relative to the record's directory
    first, then relative to the repository root (the E6 record
    names its triage by the root-relative ledger path).

    v2.9 (harvest-7 audit-5 C-F6): the resolved candidate must
    be CONTAINED in the directory it was resolved against —
    a reference like ../../outside.md escaped the packet and
    bound a file outside it (the artifact path for the same
    record refuses exactly this escape)."""
    if base is not None:
        root_b = Path(base).resolve()
        candidate = (root_b / triage).resolve()
        if candidate.is_file() \
                and candidate.is_relative_to(root_b):
            return candidate
    root = _register_path().resolve().parents[1]
    candidate = (root / triage).resolve()
    if candidate.is_file() and candidate.is_relative_to(root):
        return candidate
    return None



STRUCTURED_TRIAGE_FROM_EPISODE = 18


def _structured_triage_errors(text, want_sha, stage, rule):
    """F7 structured triage (red-team landed 1, executed):
    free text containing the word ACCEPTED passed while
    recording "Disposition: NOT FIXED" — the word issued
    the verdict. From episode 18 the triage file is a
    JSON document {schema: 1, film_sha256, findings:
    [{id, disposition, ...}]}: every finding carries a
    stable id and an explicit disposition; ACCEPTED
    requires fix evidence AND re-verification bound to
    the same film hash; REJECTED requires its evidence;
    any other disposition (NOT FIXED, open, deferred...)
    refuses. An empty findings list is a clean review,
    stated structurally. Free text issues no verdict."""
    prefix = ("stage '" + stage + "' cold_review.triage_ref "
              "structured triage (docs/STAGE_RULES.md, "
              + rule + "): ")
    try:
        doc = json.loads(text)
    except ValueError:
        return [prefix + "not a JSON document — free-text "
                "triage issues no verdict from episode "
                + str(STRUCTURED_TRIAGE_FROM_EPISODE)]
    if not isinstance(doc, dict) or doc.get('schema') != 1:
        return [prefix + "schema must be 1"]
    errors = []
    if doc.get('film_sha256') != want_sha:
        errors.append(prefix + "film_sha256 does not bind "
                      "the reviewed film hash")
    findings = doc.get('findings')
    if not isinstance(findings, list):
        return errors + [prefix + "findings must be a list"]
    seen = set()
    for f in findings:
        if not isinstance(f, dict):
            errors.append(prefix + "finding is not an object")
            continue
        fid = f.get('id')
        if not isinstance(fid, str) or not fid.strip():
            errors.append(prefix + "finding carries no "
                          "stable id")
            continue
        if fid in seen:
            errors.append(prefix + "duplicate finding id "
                          + repr(fid))
        seen.add(fid)
        disposition = f.get('disposition')
        if disposition == 'ACCEPTED':
            if not (isinstance(f.get('fix_evidence'), str)
                    and f['fix_evidence'].strip()):
                errors.append(
                    prefix + "finding " + fid + " ACCEPTED "
                    "without fix_evidence")
            if f.get('reverified_film_sha256') != want_sha:
                errors.append(
                    prefix + "finding " + fid + " ACCEPTED "
                    "without re-verification bound to the "
                    "same film hash")
        elif disposition == 'REJECTED':
            if not (isinstance(f.get('evidence'), str)
                    and f['evidence'].strip()):
                errors.append(
                    prefix + "finding " + fid + " REJECTED "
                    "without evidence")
        else:
            errors.append(
                prefix + "finding " + fid + " disposition "
                + repr(disposition) + " is not ACCEPTED or "
                "REJECTED — an unfixed accepted finding "
                "does not pass")
    return errors


def _cold_review_errors(stage, entry, base=None, ep_num=None,
                        record=None):
    """The cold-review gate (owner decision, 2026-11-22).

    A scene_sample / full_render entry dated on or after
    COLD_REVIEW_CUTOFF stands only with a structured cold_review
    record of the exact delivered file. An entry whose date cannot
    be parsed cannot prove it predates the gate, so the gate
    applies (fail closed). Programme item (k): from
    COLD_REVIEW_FROM_EPISODE the episode key decides whenever
    the record carries an episode identity.

    Audit finding 5a (owner order, 2026-12-10): from
    AUDIT_SEAL_FROM_EPISODE the final_package seal stands
    only with the same F7 evidence — the typed cold_review
    artifact bound to the full_render film it packages —
    so the package cannot seal over a film whose final
    cold review was never recorded, even if the
    full_render entry was sealed before this check
    existed. Earlier final_package entries (E11-E17
    included) are never re-judged under it.
    """
    rule = COLD_REVIEW_RULES[stage]
    entry_date = _applicability_date(entry)
    if stage == 'final_package':
        if ep_num is None or ep_num < AUDIT_SEAL_FROM_EPISODE:
            return []
    elif not _era_reached(entry_date, COLD_REVIEW_CUTOFF, ep_num,
                          COLD_REVIEW_FROM_EPISODE, none=True):
        return []
    if stage == 'scene_sample' \
            and _sample_web_review_removed(entry, ep_num=ep_num):
        # Programme item (m): the sample-stage web review
        # is removed for entries made under the new sample
        # path — the deterministic pre-cut checks, the D16
        # factual pass and the owner's viewing are the
        # sample stage's review. The full_render gate (F7)
        # is untouched at every date.
        return []
    review = entry.get('cold_review')
    if not isinstance(review, dict):
        return ["stage '" + stage + "' must carry a cold_review record "
                '{file_sha256, routes, triage_ref}: a cold review of the '
                'exact delivered file is required before the file is '
                'delivered to the owner (docs/STAGE_RULES.md, ' + rule + ')']
    errors = []
    # Finding 6: when the stage artifact is a JSON manifest that
    # declares the delivered media's hash, the review binds the
    # MEDIA, not the manifest that names it.
    media_sha = None
    if base is not None:
        media_sha, _media_file = _json_media(base, entry)
    want_sha = media_sha if media_sha is not None else entry.get('sha256')
    if stage == 'final_package' and isinstance(record, dict):
        # The reviewed file is the film being packaged: the
        # full_render entry's media (or artifact) hash, not
        # the package artifact's own hash.
        full = (record.get('stages') or {}).get('full_render')
        if isinstance(full, dict):
            full_media = None
            if base is not None:
                full_media, _f = _json_media(base, full)
            want_sha = full_media if full_media is not None \
                else full.get('sha256')
    if review.get('file_sha256') != want_sha:
        errors.append(
            "stage '" + stage + "' cold_review.file_sha256 does not match "
            + ('the full_render film hash this package ships'
               if stage == 'final_package' else
               'the media hash declared by the stage manifest'
               if media_sha is not None else
               "the stage artifact's recorded SHA-256") +
            " — the review must be "
            'of the exact delivered file, and a re-render invalidates it '
            '(docs/STAGE_RULES.md, ' + rule + ')')
    routes = review.get('routes')
    flip_era = ep_num is not None and ep_num >= AUDIT_SEAL_FROM_EPISODE
    if (not isinstance(routes, list) or not routes
            or any(not isinstance(r, str) or not r.strip()
                   for r in routes)
            or (not flip_era and COLD_REVIEW_ROUTE not in routes)):
        errors.append(
            "stage '" + stage + "' cold_review.routes must list the "
            'independent routes that actually ran'
            + ('' if flip_era else
               ' and include ' + "'" + COLD_REVIEW_ROUTE + "'"
               ' (the Gemini web route is mandatory pre-flip)')
            + ' (docs/STAGE_RULES.md, ' + rule + ')')
    triage = review.get('triage_ref')
    if not isinstance(triage, str) or not triage.strip():
        errors.append(
            "stage '" + stage + "' cold_review.triage_ref must reference "
            'the recorded triage of every cold-review finding '
            '(accepted / rejected-with-evidence / sample-context) '
            '(docs/STAGE_RULES.md, ' + rule + ')')
    else:
        # Item H: the reference must resolve to a real structured
        # triage file; entries sealed by the current tooling must
        # also pin its SHA-256 inside cold_review.
        resolved = _resolve_triage(base, triage)
        if resolved is None:
            errors.append(
                "stage '" + stage + "' cold_review.triage_ref '" + triage +
                "' does not resolve to an existing file (looked relative "
                'to the record directory and the repository root) — the '
                'triage receipt must be a real recorded file '
                '(docs/STAGE_RULES.md, ' + rule + ')')
        else:
            text = resolved.read_text(encoding='utf-8', errors='replace')
            if ep_num is not None and ep_num >= \
                    STRUCTURED_TRIAGE_FROM_EPISODE:
                errors.extend(_structured_triage_errors(
                    text, want_sha, stage, rule))
            elif not re.search(r'ACCEPTED|REJECTED', text):
                errors.append(
                    "stage '" + stage + "' cold_review.triage_ref '" +
                    triage + "' holds no structured triage (no ACCEPTED / "
                    'REJECTED finding verdicts) — the receipt must record '
                    'the verdict and evidence per finding '
                    '(docs/STAGE_RULES.md, ' + rule + ')')
            if 'sealed_on' in entry or (
                    ep_num is not None
                    and ep_num >= AUDIT_SEAL_FROM_EPISODE):
                # From the audit-seal era the triage hash is
                # part of the typed artifact itself, sealed
                # or not (finding 5a).
                digest = _digest(resolved.read_bytes())
                if review.get('triage_sha256') != digest:
                    errors.append(
                        "stage '" + stage + "' cold_review.triage_sha256 "
                        'does not match the triage file at ' + triage +
                        ' — the receipt stored in the record must be the '
                        'exact triage file (docs/STAGE_RULES.md, ' +
                        rule + ')')
    return errors


# ------------------------------------------------------------------
# Comparison evidence (audit finding 1; owner order,
# 2026-12-10; rule M1 + K05). M1 was attestation-only:
# a comparison could seal declaring transcripts fetched
# while the packet preserved none, or preserved public
# descriptions misread as transcripts. From
# AUDIT_SEAL_FROM_EPISODE the seal machine-checks the
# packet itself: a TYPED transcript artifact — origin,
# method, retrieval date and exact-file SHA-256 recorded
# per transcript, the hash matching the preserved bytes —
# AND a comments artifact, or an applicable
# exceptions-register row waiving M1 for this record's
# comparison stage. The two typed shapes are the ones
# production already writes: the preserved-material
# manifest (transcripts/manifest.json, programme item
# (j)) extended with the M1 provenance fields, and the
# transcript provenance document (research_stage's
# ledger.agent/owner-transcript-provenance.v1).
# Verifier item 2 (2026-12-10): that floor was too thin
# — E18 sealed with 1 of 5 selected transcripts + 6
# comments. From COMPARISON_FLOOR_FROM_EPISODE the
# entry-bound per-competitor floor
# (_comparison_floor_problems) supersedes the
# any-artifact check; E18 stands as sealed, recorded
# honestly in docs/DECISIONS.md, never re-judged.
# ------------------------------------------------------------------

_COMPARISON_PROVENANCE_PATHS = (
    'transcripts/provenance.json',
    'evidence/transcripts/provenance.json',
    'transcript-provenance.json',
    'evidence/transcript-provenance.json')
_COMPARISON_COMMENTS_PATHS = (
    'comments.json', 'comments.md', 'comments.txt',
    'evidence/comments.json', 'evidence/comments.md',
    'evidence/comments.txt')


def _packet_file(base, rel):
    """A packet-relative regular file, contained, or None."""
    if base is None:
        return None
    root = Path(base).resolve()
    cand = (root / rel).resolve()
    if cand.is_file() and not cand.is_symlink() \
            and cand.is_relative_to(root):
        return cand
    return None


def _typed_transcript_problems(base):
    """Problems with the packet's typed transcript
    artifact; [] when at least one (no cap, owner order 2026-12-10)
    transcript stands typed with origin/method/date/
    SHA-256 recorded and hash-true."""
    manifest = _packet_file(base, 'transcripts/manifest.json')
    if manifest is not None:
        try:
            doc = json.loads(manifest.read_text(encoding='utf-8'))
        except (OSError, ValueError) as exc:
            return ['transcripts/manifest.json is unreadable: '
                    + str(exc)]
        items = doc.get('items') if isinstance(doc, dict) else None
        if not isinstance(items, list):
            return ['transcripts/manifest.json holds no items list']
        rows = [i for i in items if isinstance(i, dict)
                and i.get('type') == 'transcript']
        if not rows:
            return ['transcripts/manifest.json types no item '
                    'transcript — a preserved description is '
                    'not a transcript']
        problems = []
        for row in rows:
            name = row.get('file')
            label = name if isinstance(name, str) and name \
                else '<unnamed>'
            for field, keys in (
                    ('origin', ('origin',)),
                    ('method', ('method', 'retrieval_method')),
                    ('date', ('date', 'retrieval_date',
                              'supply_date'))):
                value = next((row.get(k) for k in keys
                              if isinstance(row.get(k), str)
                              and row.get(k).strip()), None)
                if value is None:
                    problems.append(
                        'typed transcript ' + label + ' records '
                        'no ' + field)
                elif field == 'date' \
                        and _parse_date(value) is None:
                    problems.append(
                        'typed transcript ' + label + ' records '
                        'an unparseable date ' + repr(value))
            sha = row.get('sha256')
            preserved = _packet_file(
                base, 'transcripts/' + str(name)) \
                if isinstance(name, str) and '/' not in name \
                and '\\' not in name else None
            if preserved is None:
                problems.append(
                    'typed transcript ' + label + ' is not '
                    'preserved in transcripts/')
            elif not isinstance(sha, str) \
                    or _digest(preserved.read_bytes()) != sha:
                problems.append(
                    'typed transcript ' + label + ' SHA-256 '
                    'does not match the preserved bytes')
        return problems
    for rel in _COMPARISON_PROVENANCE_PATHS:
        prov = _packet_file(base, rel)
        if prov is None:
            continue
        try:
            doc = json.loads(prov.read_text(encoding='utf-8'))
        except (OSError, ValueError) as exc:
            return [rel + ' is unreadable: ' + str(exc)]
        if not isinstance(doc, dict) \
                or not isinstance(doc.get('origin'), str) \
                or not doc['origin'].strip():
            return [rel + ' records no origin']
        rows = doc.get('transcripts')
        if not isinstance(rows, list) or not rows:
            return [rel + ' lists no transcripts']
        problems = []
        for row in rows:
            if not isinstance(row, dict):
                problems.append(rel + ' transcript row is not '
                                'an object')
                continue
            label = row.get('transcript_file') or '<unnamed>'
            method = row.get('retrieval_method') \
                or row.get('method')
            if not isinstance(method, str) or not method.strip():
                problems.append(
                    'typed transcript ' + str(label)
                    + ' records no method')
            day = row.get('retrieval_date') \
                or row.get('supply_date') or row.get('date')
            if _parse_date(day) is None:
                problems.append(
                    'typed transcript ' + str(label)
                    + ' records no parseable retrieval date')
            preserved = _packet_file(base, str(label)) \
                if isinstance(label, str) else None
            if preserved is None:
                problems.append(
                    'typed transcript ' + str(label)
                    + ' is not preserved in the packet')
            elif _digest(preserved.read_bytes()) \
                    != row.get('sha256'):
                problems.append(
                    'typed transcript ' + str(label)
                    + ' SHA-256 does not match the preserved '
                    'bytes')
        return problems
    return ['no typed transcript artifact in the packet '
            '(transcripts/manifest.json typing a transcript '
            'with origin/method/date/SHA-256, or a transcript '
            'provenance document)']


def _comments_artifact_problems(base):
    """Problems with the packet's comments artifact (K05:
    competitor comments are part of the gap analysis);
    [] when a comments artifact stands in the packet."""
    for rel in _COMPARISON_COMMENTS_PATHS:
        path = _packet_file(base, rel)
        if path is None:
            continue
        if path.suffix == '.json':
            try:
                doc = json.loads(path.read_text(encoding='utf-8'))
            except (OSError, ValueError) as exc:
                return [rel + ' is unreadable: ' + str(exc)]
            rows = doc.get('comments') \
                if isinstance(doc, dict) else doc
            if not isinstance(rows, list) or not rows:
                return [rel + ' holds no comments list']
            def _text(row):
                if isinstance(row, str):
                    return row.strip()
                if isinstance(row, dict):
                    for key in ('text', 'comment', 'body',
                                'content'):
                        if isinstance(row.get(key), str) \
                                and row[key].strip():
                            return row[key].strip()
                return ''
            if not any(_text(r) for r in rows):
                return [rel + ' holds no comment text']
            return []
        if path.read_text(encoding='utf-8',
                          errors='replace').strip():
            return []
        return [rel + ' is empty']
    return ['no comments artifact in the packet ('
            + ', '.join(_COMPARISON_COMMENTS_PATHS) + ')']


def _comparison_floor_problems(entry, base=None):
    """Problems with the per-competitor evidence floor
    (verifier item 2; COMPARISON_FLOOR_FROM_EPISODE).

    The comparison entry names the selected competitor
    set and binds each competitor's evidence (the T6
    demand-evidence pattern):

        comparison_evidence: {competitors: [
          {video_id,
           transcript: {artifact, sha256, origin, method,
                        date}
             XOR no_captions: {method, date, detail},
           comments: {artifact, sha256, count, route}}]}

    Floor, per selected competitor: a typed (origin/
    method/date recorded), hash-bound transcript
    artifact preserved in the packet, OR a recorded
    no-captions record (method/date/detail — captions
    were sought and none exist; a description is never
    a transcript); AND a comments artifact from the
    standing commentThreads route (scripts/
    comment_mining.py, timeledger.comments.v1) bound by
    SHA-256, its route naming commentThreads, the
    artifact's own source naming commentThreads and its
    video_id matching the competitor, with the recorded
    count equal to the comments actually preserved —
    zero comments recorded honestly as count 0 with an
    empty list passes; a count the artifact does not
    carry, or comment rows without text inflating it,
    refuses. The selected set itself must be non-empty
    with no competitor named twice: coverage of an
    empty or duplicated set is not a comparison.
    """
    evidence = entry.get('comparison_evidence') \
        if isinstance(entry, dict) else None
    competitors = evidence.get('competitors') \
        if isinstance(evidence, dict) else None
    if not isinstance(competitors, list) or not competitors:
        return ['the comparison entry carries no '
                'comparison_evidence record naming the '
                'selected competitors '
                '{competitors: [{video_id, transcript | '
                'no_captions, comments}]}']
    problems = []
    seen = set()
    for row in competitors:
        if not isinstance(row, dict):
            problems.append('a selected competitor row is '
                            'not an object')
            continue
        vid = row.get('video_id')
        if not isinstance(vid, str) \
                or not re.fullmatch(r'[A-Za-z0-9_-]{11}', vid):
            problems.append(
                'selected competitor carries no exact '
                '11-char video_id: ' + repr(vid))
            continue
        if vid in seen:
            problems.append('competitor ' + vid
                            + ' is selected twice')
            continue
        seen.add(vid)
        transcript = row.get('transcript')
        no_captions = row.get('no_captions')
        if bool(transcript) == bool(no_captions):
            problems.append(
                'competitor ' + vid + ' binds '
                + ('both a transcript and a no-captions '
                   'record — exactly one stands'
                   if transcript else
                   'neither a transcript artifact nor a '
                   'recorded no-captions record'))
        elif isinstance(transcript, dict):
            for field in ('origin', 'method'):
                if not isinstance(transcript.get(field), str) \
                        or not transcript[field].strip():
                    problems.append(
                        'competitor ' + vid + ' transcript '
                        'records no ' + field)
            if _parse_date(transcript.get('date')) is None:
                problems.append(
                    'competitor ' + vid + ' transcript '
                    'records no parseable date')
            artifact = transcript.get('artifact')
            path = _packet_file(base, artifact) \
                if isinstance(artifact, str) else None
            if path is None:
                problems.append(
                    'competitor ' + vid + ' transcript '
                    'artifact ' + repr(artifact)
                    + ' is not a preserved packet file')
            elif transcript.get('sha256') \
                    != _digest(path.read_bytes()):
                problems.append(
                    'competitor ' + vid + ' transcript '
                    'SHA-256 does not match the preserved '
                    'bytes')
        elif isinstance(no_captions, dict):
            for field in ('method', 'detail'):
                if not isinstance(no_captions.get(field), str) \
                        or not no_captions[field].strip():
                    problems.append(
                        'competitor ' + vid + ' no-captions '
                        'record records no ' + field)
            if _parse_date(no_captions.get('date')) is None:
                problems.append(
                    'competitor ' + vid + ' no-captions '
                    'record records no parseable date')
        else:
            problems.append(
                'competitor ' + vid + ' transcript / '
                'no-captions evidence is not an object')
        comments = row.get('comments')
        if not isinstance(comments, dict):
            problems.append(
                'competitor ' + vid + ' binds no comments '
                'artifact {artifact, sha256, count, route}')
            continue
        route = comments.get('route')
        if not isinstance(route, str) \
                or 'commentThreads' not in route:
            problems.append(
                'competitor ' + vid + ' comments route '
                + repr(route) + ' does not name the '
                'standing commentThreads route')
        count = comments.get('count')
        if not isinstance(count, int) \
                or isinstance(count, bool) or count < 0:
            problems.append(
                'competitor ' + vid + ' comments record '
                'no honest count (an integer >= 0; zero '
                'comments is recorded as 0)')
            count = None
        artifact = comments.get('artifact')
        path = _packet_file(base, artifact) \
            if isinstance(artifact, str) else None
        if path is None:
            problems.append(
                'competitor ' + vid + ' comments artifact '
                + repr(artifact)
                + ' is not a preserved packet file')
            continue
        raw = path.read_bytes()
        if comments.get('sha256') != _digest(raw):
            problems.append(
                'competitor ' + vid + ' comments SHA-256 '
                'does not match the preserved bytes')
            continue
        try:
            doc = json.loads(raw.decode('utf-8'))
        except (UnicodeDecodeError, ValueError) as exc:
            problems.append(
                'competitor ' + vid + ' comments artifact '
                'is unreadable: ' + str(exc))
            continue
        if not isinstance(doc, dict) \
                or doc.get('schema') \
                != 'timeledger.comments.v1':
            problems.append(
                'competitor ' + vid + ' comments artifact '
                'is not typed timeledger.comments.v1 (the '
                'standing commentThreads route output)')
            continue
        if doc.get('video_id') != vid:
            problems.append(
                'competitor ' + vid + ' comments artifact '
                'was collected for '
                + repr(doc.get('video_id'))
                + ', not this competitor')
        source = doc.get('route') or doc.get('source')
        if not isinstance(source, str) \
                or 'commentThreads' not in source:
            problems.append(
                'competitor ' + vid + ' comments artifact '
                'source ' + repr(source) + ' does not name '
                'the standing commentThreads route')
        rows = doc.get('comments')
        if not isinstance(rows, list):
            problems.append(
                'competitor ' + vid + ' comments artifact '
                'holds no comments list')
            continue
        if count is not None and len(rows) != count:
            problems.append(
                'competitor ' + vid + ' comments count is '
                'recorded as ' + str(count) + ' but the '
                'artifact preserves ' + str(len(rows))
                + ' — the recorded count must be the '
                'evidence actually held (zero recorded '
                'honestly as zero)')
        for comment in rows:
            text = comment.strip() \
                if isinstance(comment, str) else ''
            if isinstance(comment, dict):
                text = next(
                    (comment[k].strip() for k in
                     ('text', 'comment', 'body', 'content')
                     if isinstance(comment.get(k), str)
                     and comment[k].strip()), '')
            if not text:
                problems.append(
                    'competitor ' + vid + ' comments '
                    'artifact carries a comment row with '
                    'no text — empty rows do not count as '
                    'comment evidence')
                break
    return problems


def _comparison_evidence_errors(entry, base=None,
                                record_path=None, ep_num=None):
    """The comparison seal's evidence check (finding 1).

    Era: AUDIT_SEAL_FROM_EPISODE and later only, judged
    on the record's episode identity; closed packets
    E11-E17 never reach it (episode key, and
    stage_check_errors' closed-packet carve-out). An
    applicable register row waiving M1 for this record's
    comparison stage stands in place of both artifacts.
    From COMPARISON_FLOOR_FROM_EPISODE the per-competitor
    floor (_comparison_floor_problems) supersedes the
    any-transcript/any-comments check: E18 sealed under
    that thinner check and is never re-judged under the
    floor. The gating producer recomputes this same
    function for release, so the floor binds there too.
    """
    if ep_num is None or ep_num < AUDIT_SEAL_FROM_EPISODE:
        return []
    by_id, register_errors = _load_register()
    if register_errors:
        return ["stage 'comparison' M1 evidence cannot be "
                'judged: the exceptions register is '
                'defective: ' + '; '.join(register_errors)
                + ' (docs/STAGE_RULES.md, M1)']
    for row_id in sorted(by_id or {}):
        if (by_id[row_id] or {}).get('rule') != 'M1':
            continue
        _row, problems, _errs = _applicable_rows(
            row_id, 'M1', record_path, 'comparison',
            _applicability_date(entry))
        if not problems:
            return []
    if ep_num >= COMPARISON_FLOOR_FROM_EPISODE:
        return ["stage 'comparison' M1 evidence: " + p
                + ' — from episode '
                + str(COMPARISON_FLOOR_FROM_EPISODE)
                + ' the comparison seal requires, per '
                'selected competitor, a typed hash-bound '
                'transcript artifact or a recorded '
                'no-captions record AND a comments '
                'artifact from the standing commentThreads '
                'route with its recorded count (zero '
                'recorded honestly as zero), bound in the '
                "entry's comparison_evidence, or an "
                'exceptions-register row waiving M1 for '
                'this record (docs/STAGE_RULES.md, M1; '
                'verifier item 2, 2026-12-10)'
                for p in _comparison_floor_problems(
                    entry, base)]
    problems = _typed_transcript_problems(base) \
        + _comments_artifact_problems(base)
    return ["stage 'comparison' M1 evidence: " + p
            + ' — from episode '
            + str(AUDIT_SEAL_FROM_EPISODE)
            + ' the comparison seal requires a typed '
            'transcript artifact (origin/method/date/'
            'SHA-256 recorded) and a comments artifact in '
            'the packet, or an exceptions-register row '
            'waiving M1 for this record (docs/STAGE_RULES.md, '
            'M1; audit finding 1, owner order 2026-12-10)'
            for p in problems]


# ------------------------------------------------------------------
# Claim verification before text lock (E18 B-3; rule X8).
# The factual/claim pass must COMPLETE before the text
# locks: from CLAIM_VERIFICATION_FROM_EPISODE the
# text_lock entry binds entry['claim_verification']
# {artifact, sha256} to a typed artifact
# (timeledger.claim-verification.v1) recording, per
# claim, a verdict against its source, bound by hash to
# the exact narration bytes being locked and dated on or
# before the lock. Any unsupported/unresolved claim
# refuses the seal — a wrong figure fails here, before
# narration, scenes and render spend anything.
# ------------------------------------------------------------------

_CLAIM_VERDICTS = ('supported', 'confirmed',
                   'corrected', 'removed')


_CONVERSION_CHECKS = None


def _conversion_checks():
    """The frozen conversion-checks module (X3 narration
    numbers), loaded lazily like lean_contract — the
    figure/ledger machinery has one home and X8 reuses
    it instead of re-implementing number binding."""
    global _CONVERSION_CHECKS
    if _CONVERSION_CHECKS is None:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            'conversion_checks',
            _frozen_tools_dir() / 'conversion_checks.py')
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _CONVERSION_CHECKS = mod
    return _CONVERSION_CHECKS


# Exemption reason codes (verification round-2 Batch 2,
# item 6): free-text figure/claim exemptions are deleted
# — "ok" exempted anything. An exemption stands only on
# a fixed reason code whose shape the gate can check, or
# on an applicable exceptions-register row (rule
# 'X8-EXEMPTION', this record, text_lock stage).
_CLAIM_EXEMPTION_CODES = ('not-in-narration',
                          'duplicate-of-verified')
_FIGURE_EXEMPTION_CODES = ('date', 'episode-number',
                           'section-reference',
                           'page-reference')


def _exemption_problem(row, codes, record_path, entry):
    """None when the exemption row stands, else why not."""
    if row.get('reason_code') in codes:
        return None
    register = row.get('register')
    if isinstance(register, str) and register.strip():
        _row, problems, _errs = _applicable_rows(
            register, 'X8-EXEMPTION', record_path,
            'text_lock', _applicability_date(entry))
        if not problems:
            return None
        return ('register exemption ' + register
                + ' does not apply here ('
                + ', '.join(problems) + ')')
    return ('free-text exemption reason '
            + repr(row.get('reason'))
            + ' does not exempt — an exemption needs a '
            'reason_code in {' + ', '.join(codes)
            + '} or an applicable X8-EXEMPTION '
            'exceptions-register row')


def _fabricated_locator(locator):
    """A URL that cannot be a real source by construction
    (example.invalid and kin) — shape-only acceptance
    waved these through (Batch 2 item 5)."""
    if not isinstance(locator, str):
        return False
    match = re.match(r'https?://([^/\s]+)',
                     locator.strip(), re.IGNORECASE)
    if not match:
        return False
    host = match.group(1).split(':')[0].casefold()
    return host in ('example.com', 'example.org',
                    'example.net', 'localhost') \
        or host.endswith(('.invalid', '.example',
                          '.test', '.localhost'))


def _pinpoint_norm(text):
    folded = (text.replace('\u201c', '"')
              .replace('\u201d', '"')
              .replace('\u2018', "'")
              .replace('\u2019', "'")
              .replace('\u2014', '-')
              .replace('\u2013', '-'))
    return re.sub(r'\s+', ' ', folded).strip().casefold()


def _bound_packet_bytes(base, binding, label, problems):
    """Bytes of a hash-bound packet file, or None with
    the problem recorded."""
    artifact = binding.get('artifact') \
        if isinstance(binding, dict) else None
    path = _packet_file(base, artifact) \
        if isinstance(artifact, str) else None
    if path is None:
        problems.append(label + ' ' + repr(artifact)
                        + ' is not a preserved packet file')
        return None
    raw = path.read_bytes()
    if binding.get('sha256') != _digest(raw):
        problems.append(label + ' SHA-256 does not match '
                        'the preserved bytes')
        return None
    return raw


def _source_evidence_problems(doc, claims, base):
    """Source authenticity (Batch 2 item 5): shape-only
    locator acceptance ends. The artifact carries
    `sources`: one source-evidence record per source
    {id, locator, snapshot {artifact, sha256}, pinpoint
    [, transcription {artifact, sha256}]} — the fetched
    snapshot (or, for archive/print, the preserved
    snapshot/photo) hash-bound in the packet, and the
    quoted pinpoint substring-matching the snapshot text
    (or its transcription, for a binary snapshot/photo).
    Every non-removed claim references its source by
    `source_evidence` id. A fabricated URL and an
    invented pinpoint with no snapshot fail here.
    Returns (problems, sources_by_id, claim_source)."""
    problems = []
    by_id = {}
    claim_source = {}
    sources = doc.get('sources')
    if sources is not None and not isinstance(sources, list):
        problems.append('artifact sources is not a list of '
                        'source-evidence records')
        sources = []
    seen_artifacts = {}
    seen_shas = {}
    for source in sources or []:
        if not isinstance(source, dict):
            problems.append('a source-evidence row is not '
                            'a record')
            continue
        sid = source.get('id')
        if not isinstance(sid, str) or not sid.strip():
            problems.append('a source-evidence row records '
                            'no id')
            continue
        if sid in by_id:
            problems.append('source ' + sid
                            + ' is recorded twice')
        by_id[sid] = source
        locator = source.get('locator')
        if not _is_source_locator(locator) \
                or _fabricated_locator(locator):
            problems.append(
                'source ' + sid + ' locator '
                + repr(locator) + ' is not a real source '
                'locator — a fabricated or placeholder '
                'locator verifies nothing')
        snapshot = source.get('snapshot')
        raw = _bound_packet_bytes(
            base, snapshot,
            'source ' + sid + ' snapshot', problems) \
            if isinstance(snapshot, dict) else None
        if not isinstance(snapshot, dict):
            problems.append(
                'source ' + sid + ' binds no snapshot '
                '{artifact, sha256} — a locator without '
                'the preserved source bytes is shape, '
                'not evidence')
        elif raw is not None:
            artifact = snapshot.get('artifact')
            sha = _digest(raw)
            for seen, key, label in (
                    (seen_artifacts, artifact, 'artifact'),
                    (seen_shas, sha, 'sha256')):
                other = seen.get(key)
                if other is not None and other != sid:
                    problems.append(
                        'sources ' + other + ' and ' + sid
                        + ' bind the same snapshot ' + label
                        + ' — one source-evidence file per '
                        'source')
                seen.setdefault(key, sid)
        pinpoint = source.get('pinpoint')
        if not isinstance(pinpoint, str) \
                or len(pinpoint.split()) < 4 \
                or len(pinpoint.strip()) < 20:
            problems.append(
                'source ' + sid + ' pinpoint '
                + repr(pinpoint) + ' is not a quoted '
                'pinpoint (at least 4 words / 20 '
                'characters of the source text)')
            continue
        texts = []
        if raw is not None:
            try:
                texts.append(raw.decode('utf-8'))
            except UnicodeDecodeError:
                pass
        transcription = source.get('transcription')
        if transcription is not None:
            traw = _bound_packet_bytes(
                base, transcription,
                'source ' + sid + ' transcription',
                problems)
            if traw is not None:
                try:
                    texts.append(traw.decode('utf-8'))
                except UnicodeDecodeError:
                    problems.append(
                        'source ' + sid + ' transcription '
                        'is not text')
        if raw is not None and not texts:
            problems.append(
                'source ' + sid + ' snapshot is not text '
                'and binds no transcription — the '
                'pinpoint cannot be checked against a '
                'photo alone')
        elif texts and not any(
                _pinpoint_norm(pinpoint)
                in _pinpoint_norm(text) for text in texts):
            problems.append(
                'source ' + sid + ' pinpoint does not '
                'appear in its preserved snapshot — an '
                'invented pinpoint verifies nothing')
    for claim in claims:
        if not isinstance(claim, dict):
            continue
        cid = claim.get('id')
        if not isinstance(cid, str) \
                or claim.get('verdict') == 'removed':
            continue
        ref = claim.get('source_evidence')
        source = by_id.get(ref) \
            if isinstance(ref, str) else None
        if source is None:
            problems.append(
                'claim ' + cid + ' references no '
                'source-evidence record (source_evidence '
                + repr(ref) + ') — every verified claim '
                'binds its preserved source snapshot + '
                'pinpoint')
            continue
        claim_source[cid] = source
        stated = claim.get('source')
        if stated is not None and (
                not isinstance(stated, str)
                or stated.strip()
                != str(source.get('locator')).strip()):
            problems.append(
                'claim ' + cid + ' source '
                + repr(stated) + ' does not match its '
                'source-evidence locator '
                + repr(source.get('locator')))
    return problems, by_id, claim_source


def _claim_ledger_problems(doc, claims, entry, base,
                           record_path=None,
                           claim_source=None):
    """Batch C item 10 + verification round-2 Batch 2:
    the verification must cover the narration against
    the claim ledger, not merely list hand-written rows.
    The artifact binds the packet's claim-ledger.csv
    {artifact, sha256}; every verified claim id stands
    in the ledger, every ledger claim is verified or
    exempted on a reason code / register row (free text
    deleted) or removed/banned in the ledger's own
    status, ledger sources match the claim's
    source-evidence locator, and every figure in the
    locked narration — digit or spelled out — binds a
    ledger value (the X3 machinery), every bare year is
    accounted by a ledger claim or a date exemption,
    and every relative comparison is declared against a
    verified ledger claim. The E18 wrong-1779 shape
    fails here, before the lock."""
    problems = []
    binding = doc.get('claim_ledger')
    if not isinstance(binding, dict):
        return ['artifact binds no claim_ledger '
                '{artifact, sha256} — verification '
                'without the ledger verifies nothing']
    artifact = binding.get('artifact')
    path = _packet_file(base, artifact) \
        if isinstance(artifact, str) else None
    if path is None:
        return ['claim_ledger artifact ' + repr(artifact)
                + ' is not a preserved packet file']
    raw = path.read_bytes()
    if binding.get('sha256') != _digest(raw):
        return ['claim_ledger SHA-256 does not match the '
                'preserved bytes']
    text = raw.decode('utf-8', errors='replace')
    reader = csv.DictReader(io.StringIO(text))
    fields = reader.fieldnames or []
    if 'claim_id' not in fields or 'claim' not in fields:
        return ['claim ledger carries no '
                'claim_id,claim header']
    ledger = {}
    for row in reader:
        cid = (row.get('claim_id') or '').strip()
        if not cid:
            continue
        if cid in ledger:
            problems.append(
                'claim ledger lists ' + cid + ' twice')
        ledger[cid] = row
    if not ledger:
        problems.append('claim ledger lists no claims')
    verified = {c.get('id') for c in claims
                if isinstance(c, dict)}
    for cid in sorted(verified - set(ledger)):
        problems.append(
            'claim ' + str(cid) + ' is verified but '
            'stands in no claim-ledger row')
    narration_rel = entry.get('artifact')
    narration_path = _packet_file(base, narration_rel) \
        if isinstance(narration_rel, str) else None
    narration = narration_path.read_text(
        encoding='utf-8', errors='replace') \
        if narration_path is not None else None
    exempted = set()
    for row in doc.get('exempted') or []:
        if not isinstance(row, dict) \
                or not isinstance(row.get('id'), str):
            problems.append('an exempted row records no '
                            'claim id')
            continue
        cid = row['id']
        problem = _exemption_problem(
            row, _CLAIM_EXEMPTION_CODES, record_path,
            entry)
        if problem is None \
                and row.get('reason_code') \
                == 'duplicate-of-verified' \
                and row.get('of') not in verified:
            problem = ('duplicate-of-verified exemption '
                       'names no verified claim (of: '
                       + repr(row.get('of')) + ')')
        if problem is None \
                and row.get('reason_code') \
                == 'not-in-narration' \
                and narration is not None \
                and cid in ledger \
                and _pinpoint_norm(
                    ledger[cid].get('claim') or '') \
                and _pinpoint_norm(
                    ledger[cid].get('claim') or '') \
                in _pinpoint_norm(narration):
            problem = ('not-in-narration exemption but '
                       'the ledger claim text stands in '
                       'the locked narration')
        if problem is not None:
            problems.append('ledger claim ' + cid
                            + ' exemption: ' + problem)
        else:
            exempted.add(cid)
    for cid, row in sorted(ledger.items()):
        status = (row.get('status') or '').strip().casefold()
        if cid not in verified and cid not in exempted \
                and status not in ('removed', 'banned',
                                   'rejected'):
            problems.append(
                'ledger claim ' + cid + ' is not '
                'verified and not exempted on a reason '
                'code or register row — every ledger '
                'claim is accounted for before the lock')
        if status not in ('removed', 'banned', 'rejected') \
                and 'source' in fields:
            source = (claim_source or {}).get(cid)
            if source is not None:
                if (row.get('source') or '').strip() \
                        != str(source.get(
                            'locator')).strip():
                    problems.append(
                        'ledger claim ' + cid + ' source '
                        + repr(row.get('source'))
                        + ' does not match its '
                        'source-evidence locator '
                        + repr(source.get('locator')))
            elif not _is_source_locator(
                    row.get('source')) \
                    or _fabricated_locator(
                        row.get('source')):
                problems.append(
                    'ledger claim ' + cid + ' source '
                    + repr(row.get('source')) + ' is not '
                    'a real locator')
    # Narration figures bind the ledger (X3 machinery):
    # digit and spelled-out figures, bare years, and
    # relative comparisons. A missing narration file is
    # reported by the caller and fails closed there —
    # never a silent skip of this accounting.
    if narration is not None:
        cc = _conversion_checks()
        # Figure exemptions: reason code or register row
        # only, matched to the exact written figure, and
        # the code must fit the figure's shape (a million
        # cannot be date-exempted).
        exemptions = {}
        date_years = set()
        for row in doc.get('figure_exemptions') or []:
            if not isinstance(row, dict) \
                    or not isinstance(
                        row.get('figure'), str) \
                    or not row['figure'].strip():
                problems.append(
                    'a figure_exemptions row records no '
                    'figure')
                continue
            written = row['figure'].strip()
            problem = _exemption_problem(
                row, _FIGURE_EXEMPTION_CODES,
                record_path, entry)
            if problem is not None:
                problems.append(
                    'figure ' + repr(written)
                    + ' exemption: ' + problem)
                continue
            exemptions[_pinpoint_norm(written)] = row
            if row.get('reason_code') == 'date':
                for _w, value in cc.years_in(written):
                    date_years.add(value)
                if re.fullmatch(r'\d{4}', written):
                    date_years.add(float(written))
        # Comparisons: declared against a verified
        # ledger claim, phrase exact.
        declared_comparisons = []
        for row in doc.get('comparisons') or []:
            if not isinstance(row, dict) \
                    or not isinstance(
                        row.get('phrase'), str) \
                    or row.get('claim_id') not in verified \
                    or row.get('claim_id') not in ledger:
                problems.append(
                    'a comparisons row must name the '
                    'exact phrase and a verified ledger '
                    'claim_id: ' + repr(row))
                continue
            declared_comparisons.append(row['phrase'])
        values = cc.ledger_values_from_csv(text)
        accounted_years = set(
            cc.ledger_years_from_csv(text)) | date_years
        verdict, findings = cc.x3_narration_numbers(
            narration, values,
            spoken_figures=doc.get('spoken_figures'),
            comparisons=declared_comparisons,
            accounted_years=accounted_years)
        if verdict != 'PASS':
            # Written forms an exemption may cover: the
            # narration's own figures/years, exact match.
            written_forms = {}
            for written, value, _d, _s in \
                    cc.figures_in(narration) \
                    + cc.spelled_figures_in(narration):
                written_forms[_pinpoint_norm(written)] = \
                    value
            for written, value in cc.years_in(narration):
                written_forms[_pinpoint_norm(written)] = \
                    value
            for finding in findings:
                match = re.search(
                    r"narration (?:figure|year) '([^']*)'",
                    finding)
                row = exemptions.get(_pinpoint_norm(
                    match.group(1))) if match else None
                if row is not None:
                    code = row.get('reason_code')
                    value = written_forms.get(
                        _pinpoint_norm(match.group(1)))
                    fits = code is None or (
                        code == 'date' and value
                        is not None
                        and 1000 <= value <= 2099) or (
                        code in ('episode-number',
                                 'section-reference',
                                 'page-reference')
                        and value is not None
                        and float(value).is_integer()
                        and abs(value) < 1000)
                    if fits:
                        continue
                    problems.append(
                        'figure ' + repr(match.group(1))
                        + ' exemption reason_code '
                        + repr(code) + ' does not fit '
                        'this figure')
                    continue
                problems.append(
                    'narration figure unaccounted: '
                    + finding)
            if verdict == 'INCOMPLETE' and not findings:
                problems.append(
                    'narration figures cannot bind: '
                    'the claim ledger states no values')
    return problems


def _claim_verification_errors(entry, base=None,
                               record_path=None,
                               ep_num=None):
    """The text_lock seal's claim-verification check (X8).

    Era: CLAIM_VERIFICATION_FROM_EPISODE and later,
    judged on the record's episode identity; E18 and
    every earlier entry are exempt and never re-judged.
    An identity-less record fails closed like the
    production line (_episode_era_binds). A register row
    waiving X8 stands in place of the artifact only
    narrowed (Batch 2 item 6): stage-scoped to this
    record's text_lock, carrying a parseable `approved`
    date, and named in docs/DECISIONS.md — the whole
    check cannot be waived silently.
    """
    if not _episode_era_binds(
            ep_num, CLAIM_VERIFICATION_FROM_EPISODE,
            entry):
        return []
    by_id, register_errors = _load_register()
    if register_errors:
        return ["stage 'text_lock' X8 claim verification "
                'cannot be judged: the exceptions '
                'register is defective: '
                + '; '.join(register_errors)
                + ' (docs/STAGE_RULES.md, X8)']
    for row_id in sorted(by_id or {}):
        row = by_id[row_id] or {}
        if row.get('rule') != CLAIM_VERIFICATION_RULE:
            continue
        _row, problems, _errs = _applicable_rows(
            row_id, CLAIM_VERIFICATION_RULE, record_path,
            'text_lock', _applicability_date(entry))
        if problems:
            continue
        _path, row_stage = _row_path_stage(row.get('path'))
        if row_stage != 'text_lock':
            continue
        if _parse_date(row.get('approved')) is None:
            continue
        decisions = _register_path().parent \
            / 'DECISIONS.md'
        try:
            named = re.search(
                r'\b' + re.escape(row_id) + r'\b',
                decisions.read_text(
                    encoding='utf-8',
                    errors='replace')) is not None
        except OSError:
            named = False
        if named:
            return []
    prefix = "stage 'text_lock' X8 claim verification: "
    suffix = (' — from episode '
              + str(CLAIM_VERIFICATION_FROM_EPISODE)
              + ' the text_lock seal requires a completed '
              'claim-verification artifact bound to the '
              'locked narration bytes, every claim '
              'supported/corrected/removed against its '
              'preserved source snapshot + pinpoint, or '
              'a stage-scoped, dated, DECISIONS-named '
              'register row waiving X8 for this record '
              '(docs/STAGE_RULES.md, X8; '
              'docs/DECISIONS.md, 2026-12-10 claim '
              'verification before text lock)')
    binding = entry.get('claim_verification') \
        if isinstance(entry, dict) else None
    if not isinstance(binding, dict):
        return [prefix + 'the text_lock entry carries no '
                'claim_verification record {artifact, '
                'sha256} — factual verification completes '
                'before the text locks, not after '
                'narration and scenes' + suffix]
    problems = []
    artifact = binding.get('artifact')
    path = _packet_file(base, artifact) \
        if isinstance(artifact, str) else None
    if path is None:
        return [prefix + 'claim_verification artifact '
                + repr(artifact) + ' is not a preserved '
                'packet file' + suffix]
    raw = path.read_bytes()
    if binding.get('sha256') != _digest(raw):
        return [prefix + 'claim_verification artifact '
                'SHA-256 does not match the preserved '
                'bytes' + suffix]
    try:
        doc = json.loads(raw.decode('utf-8'))
    except (UnicodeDecodeError, ValueError) as exc:
        return [prefix + 'claim_verification artifact is '
                'unreadable: ' + str(exc) + suffix]
    if not isinstance(doc, dict) or doc.get('schema') \
            != 'timeledger.claim-verification.v1':
        problems.append('artifact is not typed '
                        'timeledger.claim-verification.v1')
        doc = doc if isinstance(doc, dict) else {}
    entry_date = _applicability_date(entry)
    day = _parse_date(doc.get('date'))
    if day is None:
        problems.append('artifact records no parseable '
                        'date')
    elif entry_date is not None and day > entry_date:
        problems.append(
            'artifact is dated ' + str(day) + ', after '
            'the text_lock entry — verification completes '
            'before the lock, not after')
    # Bound to the exact narration being locked: a
    # verification of an earlier draft proves nothing
    # about this text (the E18 B-3 shape).
    narration_rel = entry.get('artifact')
    narration_path = _packet_file(base, narration_rel) \
        if isinstance(narration_rel, str) else None
    if narration_path is None:
        # Batch 2 item 6: a missing narration file fails
        # closed — it used to skip the hash binding and
        # the whole figure accounting silently.
        problems.append(
            'locked narration artifact '
            + repr(narration_rel) + ' is not a preserved '
            'packet file — X8 cannot verify claims or '
            'figures against a missing narration')
    else:
        actual = _digest(narration_path.read_bytes())
        if doc.get('narration_sha256') != actual:
            problems.append(
                'artifact narration_sha256 does not match '
                'the locked narration bytes — the '
                'verification was run on a different text')
    claims = doc.get('claims')
    if not isinstance(claims, list) or not claims:
        problems.append('artifact carries no claims list '
                        '— an empty verification verifies '
                        'nothing')
        claims = []
    seen = set()
    for claim in claims:
        if not isinstance(claim, dict):
            problems.append('a claim row is not a record')
            continue
        cid = claim.get('id')
        if not isinstance(cid, str) or not cid.strip():
            problems.append('a claim row records no id')
            continue
        if cid in seen:
            problems.append('claim ' + cid + ' is '
                            'verified twice')
        seen.add(cid)
        verdict = claim.get('verdict')
        if verdict not in _CLAIM_VERDICTS:
            problems.append(
                'claim ' + cid + ' verdict is '
                + repr(verdict) + ' — only '
                'supported/corrected/removed may lock; '
                'an unsupported or unresolved claim '
                'blocks the text lock')
    unresolved = doc.get('unresolved')
    if unresolved:
        problems.append('artifact records unresolved '
                        'claims: ' + repr(unresolved))
    source_problems, _sources, claim_source = \
        _source_evidence_problems(doc, claims, base)
    problems.extend(source_problems)
    problems.extend(_claim_ledger_problems(
        doc, claims, entry, base,
        record_path=record_path,
        claim_source=claim_source))
    return [prefix + p + suffix for p in problems]


# ------------------------------------------------------------------
# Gate-1 demand evidence (verifier item 4; rule T6). The
# demand policy (DECISIONS 2026-12-10) required dated
# autocomplete + Trends + outlier evidence before a topic
# locks, but nothing machine-checked it: the topic seal
# attested T1-T5 and the evidence lived in prose. From
# DEMAND_EVIDENCE_FROM_EPISODE the topic entry must bind the
# three artifacts the Gate-1 scripts already write
# (scripts/gate1_autocomplete.py / gate1_trends.py /
# gate1_outlier.py, typed schemas below) by path + SHA-256
# in entry['demand_evidence'], each artifact dated, typed
# and recorded for the entry's exact target query — or an
# exceptions-register row waiving T6 for this record's topic
# stage. Existence and integrity only, never quality: an
# empty suggestions list is recorded negative evidence, and
# whether negative evidence may lock stays the human /
# waiver decision the policy names.
# ------------------------------------------------------------------

_DEMAND_EVIDENCE_KINDS = {
    'autocomplete': ('timeledger.gate1-autocomplete.v1',
                     'suggestions'),
    'trends': ('timeledger.gate1-trends.v1', 'values'),
    'outlier': ('timeledger.gate1-outlier.v1', 'videos'),
}


def _demand_evidence_errors(entry, base=None,
                            record_path=None, ep_num=None):
    """The topic seal's demand-evidence check (rule T6).

    Era: DEMAND_EVIDENCE_FROM_EPISODE and later, judged
    on the record's episode identity; E18 (in
    production) and every earlier entry are exempt. An
    identity-less record fails closed like the
    production line (_episode_era_binds, Batch 2 item
    6). An applicable register row waiving T6 for this
    record's topic stage stands in place of all three
    artifacts.
    """
    if not _episode_era_binds(
            ep_num, DEMAND_EVIDENCE_FROM_EPISODE, entry):
        return []
    by_id, register_errors = _load_register()
    if register_errors:
        return ["stage 'topic' T6 demand evidence cannot be "
                'judged: the exceptions register is '
                'defective: ' + '; '.join(register_errors)
                + ' (docs/STAGE_RULES.md, T6)']
    for row_id in sorted(by_id or {}):
        if (by_id[row_id] or {}).get('rule') \
                != DEMAND_EVIDENCE_RULE:
            continue
        _row, problems, _errs = _applicable_rows(
            row_id, DEMAND_EVIDENCE_RULE, record_path,
            'topic', _applicability_date(entry))
        if not problems:
            return []
    prefix = "stage 'topic' T6 demand evidence: "
    suffix = (' — from episode '
              + str(DEMAND_EVIDENCE_FROM_EPISODE)
              + ' the topic seal requires dated, typed, '
              'hash-bound autocomplete + Trends + outlier '
              'artifacts for the exact target query, or an '
              'exceptions-register row waiving T6 for this '
              'record (docs/STAGE_RULES.md, T6; '
              'docs/DECISIONS.md, 2026-12-10 demand '
              'evidence)')
    evidence = entry.get('demand_evidence') \
        if isinstance(entry, dict) else None
    if not isinstance(evidence, dict):
        return [prefix + 'the topic entry carries no '
                'demand_evidence record {query, autocomplete, '
                'trends, outlier}' + suffix]
    problems = []
    query = evidence.get('query')
    if not isinstance(query, str) or not query.strip():
        problems.append('demand_evidence records no exact '
                        'target query')
        query = ''
    query = query.strip()
    entry_date = _applicability_date(entry)
    for kind, (schema, content_field) in \
            _DEMAND_EVIDENCE_KINDS.items():
        binding = evidence.get(kind)
        if not isinstance(binding, dict):
            problems.append(
                'no ' + kind + ' artifact is bound '
                '(demand_evidence.' + kind
                + ' {artifact, sha256})')
            continue
        artifact = binding.get('artifact')
        path = _packet_file(base, artifact) \
            if isinstance(artifact, str) else None
        if path is None:
            problems.append(
                kind + ' artifact ' + repr(artifact)
                + ' is not a preserved packet file')
            continue
        raw = path.read_bytes()
        if binding.get('sha256') != _digest(raw):
            problems.append(
                kind + ' artifact SHA-256 does not match '
                'the preserved bytes')
            continue
        try:
            doc = json.loads(raw.decode('utf-8'))
        except (UnicodeDecodeError, ValueError) as exc:
            problems.append(kind + ' artifact is unreadable: '
                            + str(exc))
            continue
        if not isinstance(doc, dict) \
                or doc.get('schema') != schema:
            problems.append(
                kind + ' artifact is not typed ' + schema
                + ' (the Gate-1 script output shape)')
            continue
        day = _parse_date(doc.get('date'))
        if day is None:
            problems.append(
                kind + ' artifact records no parseable date')
        elif entry_date is not None and day > entry_date:
            problems.append(
                kind + ' artifact is dated ' + str(day)
                + ', after the topic entry — demand '
                'evidence is recorded before the topic '
                'locks, not after')
        doc_query = doc.get('query')
        if not isinstance(doc_query, str) \
                or not doc_query.strip():
            problems.append(kind + ' artifact records no '
                            'query')
        elif query:
            # Trends / outlier judge the exact target
            # query; autocomplete judges its stem, so the
            # stem must prefix the exact query.
            stem = doc_query.strip().casefold()
            exact = query.casefold()
            if kind == 'autocomplete':
                if not exact.startswith(stem):
                    problems.append(
                        'autocomplete stem ' + repr(doc_query)
                        + ' does not prefix the exact target '
                        'query ' + repr(query))
            elif stem != exact:
                problems.append(
                    kind + ' artifact was recorded for '
                    + repr(doc_query) + ', not the exact '
                    'target query ' + repr(query))
        if not isinstance(doc.get(content_field), list):
            problems.append(
                kind + ' artifact carries no ' + content_field
                + ' list — the recorded result itself is '
                'missing')
        if kind == 'trends' and not (
                isinstance(doc.get('direction'), str)
                and doc['direction'].strip()):
            problems.append(
                'trends artifact records no direction')
        if kind == 'outlier' and not isinstance(
                doc.get('small_channel_outliers'), list):
            problems.append(
                'outlier artifact carries no '
                'small_channel_outliers list')
    return [prefix + p + suffix for p in problems]


# ------------------------------------------------------------------
# Typed line evidence (scatter-audit Batch C, item 9;
# verification round-2 Batch 3, 2026-12-11). A
# hash-bound file is not evidence of WHAT was
# checked, and an agent-authored receipt is not
# evidence at all: the timeledger.line-* receipt
# schemas are DELETED. Every enforced item binds
# its producer / read-back artifact directly:
#   demand_evidence   Gate-1 script outputs (T6)
#   catalogue_updated series-catalogue snapshot
#   competitor_*      M1 transcript/comments binding
#   titles_3          titles / publication-package file
#   thumbnails_3      3 thumbnail image files 1280x720
#   claims_verified   X8 claim-verification artifact
#   quotes_verified   quotes_plan file
#   single_take       tts-journal.jsonl, the exact file
#                     checks.tts_journal binds
#   alignment_checked narration-alignment/1 artifact,
#                     checks.narration_alignment
#   images_licences   pool.json (licence + provenance
#                     per asset; sha = preflight's
#                     pool_sha256 when bound)
#   scenes_built      still_preflight record (the
#                     bound preflight, self-hash true)
#   sample_built      D12 completion manifest
#   factual_pass      D16 triage (hash-bound record)
#   render_complete   full-render record (the stage
#                     artifact, binding its run record)
#   final_checks      render run record gate_outcomes
#                     final_gates:final PASS on the film
#   cold_review       F7 triage (hash-bound record)
#   owner_viewing_*   timeledger.owner-approval.v1:
#                     verbatim owner message + date +
#                     film sha256 (item 8 below)
#   publish_scheduled youtube_upload_record (the
#                     upload tool's own record)
#   studio_order      youtube_studio_readback (the
#                     Studio/API read-back record)
# The same artifact file or sha256 bound to two
# distinct items refuses the seal, packet-wide
# across all stages (Batch 1). LINE_SHARED_EVIDENCE
# is empty: no producer is two items' evidence.
# docs/PRODUCTION-LINE.md states this contract; the
# tests pin doc against code.
# ------------------------------------------------------------------

LINE_SHARED_EVIDENCE = {}
# item -> producer artifact description(s) its
# evidence must be. No timeledger.line-* schema
# remains: a receipt ticking itself is refused by
# every validator below.
LINE_EVIDENCE_SCHEMAS = {
    'demand_evidence': (
        'timeledger.gate1-autocomplete.v1',
        'timeledger.gate1-trends.v1',
        'timeledger.gate1-outlier.v1'),
    'catalogue_updated':
        ('series-catalogue snapshot',),
    'competitor_transcripts_comments':
        ('comparison_evidence binding (M1)',),
    'titles_3': ('titles file (3 numbered titles)',),
    'thumbnails_3':
        ('thumbnail image files (3 x 1280x720)',),
    'claims_verified':
        ('timeledger.claim-verification.v1',),
    'quotes_verified': ('quotes_plan JSON list',),
    'single_take':
        ('tts-journal.jsonl (checks.tts_journal)',),
    'alignment_checked':
        ('narration-alignment/1 '
         '(checks.narration_alignment)',),
    'images_licences': ('pool.json',),
    'scenes_built': ('still_preflight record',),
    'sample_built':
        ('timeledger.samples-completion-manifest.v1',),
    'factual_pass': ('factual_review triage (D16)',),
    'render_complete': ('full-render record',),
    'final_checks': ('render run record gate_outcomes',),
    'cold_review': ('cold_review triage (F7)',),
    'owner_viewing_approval':
        ('timeledger.owner-approval.v1',),
    'publish_scheduled': ('youtube_upload_record',),
    'studio_order': ('youtube_studio_readback',),
}


def _is_sha256(value):
    return isinstance(value, str) and re.fullmatch(
        r'[0-9a-f]{64}', value) is not None


_SOURCE_PLACEHOLDERS = frozenset({
    'not a source', 'source', 'sources', 'tbd', 'unknown',
    'n/a', 'na', 'none', 'ledger', 'see ledger',
    'claim ledger', 'the ledger', 'placeholder', 'todo',
    'x', '-', '—'})


def _is_source_locator(value):
    """A real source locator, not a placeholder string.

    Accepts a URL, or a named document/archive locator
    carrying a pinpoint (digit or section mark): e.g.
    'Act §§17-18, FRASER', 'NARA RG 56, box 12',
    'Annual Report 1895, p. LXIII'. Rejects placeholder
    strings ('not a source') and pointers back at our
    own ledger ('ledger C01, source p.1' — the ledger is
    the claim, not its source)."""
    if not isinstance(value, str):
        return False
    text = value.strip()
    if text.casefold() in _SOURCE_PLACEHOLDERS:
        return False
    if re.match(r'https?://[^\s/]+\.[^\s/]+', text):
        # A fabricated host (example.invalid and kin) is
        # not a locator anywhere this check runs.
        return not _fabricated_locator(text)
    if re.match(r'(?i)(ledger|source|see)\b', text):
        return False
    words = re.findall(r'[A-Za-z]{2,}', text)
    return (len(text) >= 10 and len(words) >= 2
            and re.search(r'\d|§', text) is not None)


def _line_json(raw):
    try:
        doc = json.loads(raw.decode('utf-8'))
    except (UnicodeDecodeError, ValueError):
        return None
    return doc if isinstance(doc, dict) else None


def _film_shas(entry, base, record=None):
    """Hashes a film-bound artifact may name: the stage
    entry's artifact/media, or (final_package) the
    full_render film it packages."""
    shas = set()
    for candidate in (entry,):
        if isinstance(candidate, dict):
            if _is_sha256(candidate.get('sha256')):
                shas.add(candidate['sha256'])
            if base is not None:
                media, _f = _json_media(base, candidate)
                if _is_sha256(media):
                    shas.add(media)
    if isinstance(record, dict):
        full = (record.get('stages') or {}).get(
            'full_render')
        if isinstance(full, dict):
            if _is_sha256(full.get('sha256')):
                shas.add(full['sha256'])
            if base is not None:
                media, _f = _json_media(base, full)
                if _is_sha256(media):
                    shas.add(media)
    return shas


def _binding_pair(binding):
    if isinstance(binding, dict) and isinstance(
            binding.get('artifact'), str) and isinstance(
            binding.get('sha256'), str):
        return (binding['artifact'], binding['sha256'])
    return None


def _image_dimensions(raw):
    """(width, height) of a PNG or JPEG by header, or
    None. No imaging dependency: the thumbnail files
    themselves are the evidence, measured directly."""
    if raw[:8] == b'\x89PNG\r\n\x1a\n' and len(raw) >= 24 \
            and raw[12:16] == b'IHDR':
        return (int.from_bytes(raw[16:20], 'big'),
                int.from_bytes(raw[20:24], 'big'))
    if raw[:2] == b'\xff\xd8':
        i = 2
        while i + 9 < len(raw):
            if raw[i] != 0xFF:
                return None
            marker = raw[i + 1]
            if marker in (0xC0, 0xC1, 0xC2):
                return (int.from_bytes(raw[i + 7:i + 9],
                                       'big'),
                        int.from_bytes(raw[i + 5:i + 7],
                                       'big'))
            if marker in (0xD8, 0x01) or \
                    0xD0 <= marker <= 0xD7:
                i += 2
                continue
            seg = int.from_bytes(raw[i + 2:i + 4], 'big')
            if seg < 2:
                return None
            i += 2 + seg
    return None


def _license_family(lic):
    """The D4 licence family, from the ONE validator
    implementation (validate_shotlist._license_family),
    loaded by file location like the quote gate."""
    tools_dir = Path(__file__).resolve().parents[3] \
        / 'FROZEN_FORMAT_V1' / 'tools'
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        'validate_shotlist', tools_dir / 'validate_shotlist.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module._license_family(lic)


def _producer_problems(item, evidences, entry, base,
                       ep_num, record):
    """Producer-artifact validation for one done tick.

    `evidences` is [(artifact, raw)]; every item binds
    exactly one file except thumbnails_3 (three image
    files). Returns problem strings (unprefixed)."""
    problems = []

    def need(cond, msg):
        if not cond:
            problems.append(msg)

    if item == 'thumbnails_3':
        need(len(evidences) == 3,
             'thumbnails_3 binds ' + str(len(evidences))
             + ' image file(s), not 3 — the three '
             'thumbnail files themselves are the '
             'evidence')
        shas = [_digest(raw) for _a, raw in evidences]
        need(len(set(shas)) == len(shas),
             'thumbnails_3 binds the same image bytes '
             'twice — three distinct thumbnails')
        for artifact, raw in evidences:
            dims = _image_dimensions(raw)
            need(dims == (1280, 720),
                 'thumbnail ' + artifact + ' measures '
                 + repr(dims) + ', not 1280x720 '
                 'PNG/JPEG')
        return problems
    if len(evidences) != 1:
        return ['item ' + item + ' binds '
                + str(len(evidences)) + ' evidence '
                'files, not exactly one producer '
                'artifact']
    artifact, raw = evidences[0]
    sha = _digest(raw)
    doc = _line_json(raw)
    film = _film_shas(entry, base, record)
    checks = entry.get('checks') \
        if isinstance(entry.get('checks'), dict) else {}

    if item == 'catalogue_updated':
        need(doc is not None
             and doc.get('record') == 'series-catalogue',
             'evidence is not a series-catalogue '
             'snapshot (record=series-catalogue) — '
             'the catalogue file itself is the '
             'evidence, not a receipt about it')
        if doc is not None:
            queue = doc.get('queue')
            need(isinstance(queue, list) and bool(queue)
                 and all(isinstance(q, dict)
                         and isinstance(q.get('topic'), str)
                         and q['topic'].strip()
                         and isinstance(
                             q.get('card_title'), str)
                         and q['card_title'].strip()
                         for q in queue),
                 'catalogue queue is empty or a queued '
                 'topic carries no card_title')
            need(isinstance(doc.get('published'), list),
                 'catalogue carries no published list')
            in_prod = doc.get('in_production')
            need(isinstance(in_prod, dict)
                 and isinstance(in_prod.get('topic'), str)
                 and bool(in_prod['topic'].strip()),
                 'catalogue names no in_production '
                 'episode — the topic was not committed')
            if isinstance(in_prod, dict):
                if ep_num is not None:
                    need(in_prod.get('n') == ep_num,
                         'catalogue in_production is '
                         'episode ' + repr(in_prod.get('n'))
                         + ', not ' + str(ep_num))
                if isinstance(queue, list) and queue \
                        and isinstance(queue[0], dict):
                    need(queue[0].get('topic')
                         != in_prod.get('topic'),
                         'catalogue queue head still '
                         'names the in-production topic '
                         '— the catalogue was not updated')
    elif item == 'titles_3':
        text = raw.decode('utf-8', errors='replace')
        titles = []
        for line in text.splitlines():
            m = re.match(
                r'^(\d+)\.\s+(?:\*\*)?'
                r'(?:★\s*Recommended\s*—\s*)?'
                r'"(.+?)"(?:\*\*)?\s*$', line.strip())
            if m:
                titles.append(m.group(2).strip())
        need(len(set(titles)) >= 3,
             'titles file records ' + str(len(set(titles)))
             + ' distinct numbered title(s), not 3 — '
             'the titles file itself (publication '
             'package section 1 shape) is the evidence')
    elif item == 'quotes_verified':
        try:
            plan = json.loads(raw.decode('utf-8'))
        except (UnicodeDecodeError, ValueError):
            plan = None
        need(isinstance(plan, list),
             'evidence is not the quotes_plan JSON list '
             'of {text, source} entries')
        files = (entry.get('evidence') or {}).get('files') \
            if isinstance(entry.get('evidence'), dict) \
            else None
        bound = _binding_pair(
            files.get('quotes_plan')
            if isinstance(files, dict) else None)
        if bound is not None:
            need((artifact, sha) == bound,
                 'evidence is not the quotes_plan bound '
                 'in the text_lock entry evidence')
        narration = ''
        path = _packet_file(base, entry.get('artifact')) \
            if isinstance(entry.get('artifact'), str) \
            else None
        if path is not None:
            narration = path.read_text(
                encoding='utf-8', errors='replace')
        if isinstance(plan, list):
            for row in plan:
                if not isinstance(row, dict) \
                        or not isinstance(row.get('text'), str) \
                        or not row['text'].strip():
                    problems.append(
                        'a quotes_plan row records no text')
                    continue
                if narration and _fold_quote_marks(
                        row['text']) not in \
                        _fold_quote_marks(narration):
                    problems.append(
                        'planned quote '
                        + repr(row['text'][:40])
                        + ' is not a passage of the '
                        'locked narration')
                if not _is_source_locator(row.get('source')):
                    problems.append(
                        'planned quote '
                        + repr(row['text'][:40])
                        + ' source is not a real locator')
    elif item == 'single_take':
        bound = _binding_pair(checks.get('tts_journal'))
        need(bound is not None and (artifact, sha) == bound,
             'evidence is not the tts-journal.jsonl '
             'bound in checks.tts_journal — the '
             'dispatch journal itself is the evidence')
        rows = []
        for line in raw.decode(
                'utf-8', errors='replace').splitlines():
            if line.strip():
                try:
                    row = json.loads(line)
                except ValueError:
                    row = None
                if isinstance(row, dict):
                    rows.append(row)
                else:
                    problems.append(
                        'a tts-journal line is not a JSON '
                        'object — the journal is '
                        'machine-written')
        mains_ok = [r for r in rows
                    if r.get('take') == 'main'
                    and r.get('status') == 'OK']
        need(len(mains_ok) == 1
             and mains_ok[0].get('part') == 1,
             'tts-journal shows ' + str(len(mains_ok))
             + ' completed main take(s), not exactly '
             'one whole take of part 1')
        dispatch = [r for r in rows
                    if r.get('take') == 'main'
                    and r.get('status') == 'DISPATCH']
        need(len(dispatch) == 1,
             'tts-journal shows ' + str(len(dispatch))
             + ' main DISPATCH row(s), not one')
        for row in dispatch:
            need(row.get('model') == 'gemini-3.8-flash-tts',
                 'tts-journal DISPATCH model is '
                 + repr(row.get('model'))
                 + ', not gemini-3.8-flash-tts')
            need(row.get('voice') == 'Charon',
                 'tts-journal DISPATCH voice is '
                 + repr(row.get('voice'))
                 + ', not Charon')
            need(row.get('style')
                 == 'Investigative, conversational',
                 'tts-journal DISPATCH style is not '
                 'exactly "Investigative, '
                 'conversational"')
    elif item == 'alignment_checked':
        bound = _binding_pair(
            checks.get('narration_alignment'))
        need(bound is not None and (artifact, sha) == bound,
             'evidence is not the alignment artifact '
             'bound in checks.narration_alignment')
        need(doc is not None
             and doc.get('schema') == 'narration-alignment/1',
             'evidence is not a narration-alignment/1 '
             'artifact')
        if doc is not None and isinstance(record, dict):
            lock = (record.get('stages') or {}).get(
                'text_lock')
            if isinstance(lock, dict) and _is_sha256(
                    lock.get('sha256')):
                need(doc.get('narration_sha256')
                     == lock['sha256'],
                     'alignment narration_sha256 does '
                     'not match the locked narration')
    elif item == 'images_licences':
        assets = doc.get('assets') if doc else None
        need(isinstance(assets, dict) and bool(assets),
             'evidence is not pool.json with a '
             'non-empty assets map — the pool itself '
             'is the evidence')
        if isinstance(assets, dict):
            for aid, asset in sorted(assets.items()):
                if not isinstance(asset, dict):
                    problems.append(
                        'pool asset ' + str(aid)
                        + ' is not a record')
                    continue
                fam = _license_family(asset.get('license'))
                if fam not in ('PD', 'CC0', 'CC BY',
                               'CC BY-SA',
                               'generated in-house'):
                    problems.append(
                        'pool asset ' + str(aid)
                        + ' license '
                        + repr(asset.get('license'))
                        + ' is not on the D4 allowlist')
                elif fam != 'generated in-house' and not \
                        _is_source_locator(
                            asset.get('license_provenance')):
                    problems.append(
                        'pool asset ' + str(aid)
                        + ' license_provenance is not a '
                        'real locator — the licence '
                        'binds from the original source '
                        'page, never a label')
        preflight, _errs = _bound_preflight(
            entry, base, 'D6', 'no preflight binding')
        if isinstance(preflight, dict) and _is_sha256(
                preflight.get('pool_sha256')):
            need(sha == preflight['pool_sha256'],
                 'pool.json does not hash to the bound '
                 'preflight record pool_sha256 — the '
                 'licences judged are not the pool the '
                 'scenes were built from')
    elif item == 'scenes_built':
        need(doc is not None
             and doc.get('tool') == 'still_preflight.py',
             'evidence is not a still_preflight record '
             '— the preflight record itself is the '
             'evidence')
        if doc is not None:
            need(isinstance(doc.get('layers'), dict)
                 and bool(doc['layers']),
                 'preflight record carries no layers '
                 'verdicts')
            for field in ('shotlist_sha256',
                          'pool_sha256', 'cues_sha256'):
                need(_is_sha256(doc.get(field)),
                     'preflight record carries no '
                     + field)
            need(_preflight_self_hash_ok(doc),
                 'preflight record record_sha256 '
                 'self-hash does not verify')
        preflight, _errs = _bound_preflight(
            entry, base, 'D6', 'no preflight binding')
        if isinstance(preflight, dict):
            need(doc == preflight,
                 'evidence is not the preflight record '
                 'bound into the scene_sample entry')
    elif item == 'render_complete':
        need(artifact == entry.get('artifact')
             and sha == entry.get('sha256'),
             'evidence is not the full-render record '
             'the stage entry binds')
        need(doc is not None, 'full-render record is '
             'not JSON')
        if doc is not None:
            deliverable = doc.get('deliverable') \
                if isinstance(doc.get('deliverable'), dict) \
                else {}
            box = doc.get('box_master') \
                if isinstance(doc.get('box_master'), dict) \
                else {}
            need(deliverable.get('sha256') in film
                 or box.get('sha256') in film,
                 'full-render record deliverable hash '
                 'does not name the film this stage '
                 'seals')
            need(_binding_pair(doc.get('run_record'))
                 is not None,
                 'full-render record binds no machine '
                 'run record (run_record {artifact, '
                 'sha256})')
    elif item == 'final_checks':
        outcomes = doc.get('gate_outcomes') if doc else None
        need(isinstance(outcomes, list),
             'evidence is not a render run record with '
             'gate_outcomes — the recorder\'s record '
             'itself is the evidence')
        if isinstance(outcomes, list):
            matches = [e for e in outcomes
                       if isinstance(e, dict)
                       and e.get('gate') == 'final_gates'
                       and e.get('check_id')
                       == 'final_gates:final']
            need(len(matches) == 1
                 and matches[0].get('outcome') == 'PASS',
                 'run record carries no exactly-one '
                 'final_gates:final PASS outcome')
            if matches:
                need(matches[0].get('file_sha256') in film,
                     'final_gates PASS is for file hash '
                     + str(matches[0].get(
                         'file_sha256'))[:12]
                     + '…, not the exact film bytes')
        # The tick must be the run record the
        # full-render record binds.
        rel = entry.get('artifact')
        render_doc = None
        if isinstance(rel, str) and base is not None:
            path = _packet_file(base, rel)
            if path is not None:
                render_doc = _line_json(path.read_bytes())
        if isinstance(render_doc, dict):
            bound = _binding_pair(
                render_doc.get('run_record'))
            if bound is not None:
                need((artifact, sha) == bound,
                     'evidence is not the run record '
                     'bound in the full-render record')
    elif item == 'owner_viewing_approval':
        # Item 8 (Batch 3): no who-string. Approval
        # evidence is the verbatim owner approval
        # message + its date + the exact film hash,
        # recorded only from an actual owner message
        # in chat. The repo alone cannot authenticate
        # the message's origin — the chat record is
        # the audit trail (docs/PRODUCTION-LINE.md);
        # what the schema refuses is an agent-typed
        # approval with no quoted owner message.
        need(doc is not None and doc.get('schema')
             == 'timeledger.owner-approval.v1',
             'evidence is not a '
             'timeledger.owner-approval.v1 record')
        if doc is not None:
            if ep_num is not None:
                need(doc.get('episode') == ep_num,
                     'owner-approval record is for '
                     'episode ' + repr(doc.get('episode'))
                     + ', not ' + str(ep_num))
            message = doc.get('owner_message')
            need(isinstance(message, str)
                 and bool(message.strip()),
                 'owner-approval record quotes no '
                 'verbatim owner approval message — '
                 'an agent-typed approval without the '
                 'owner\'s own words is not approval '
                 'evidence')
            day = _parse_date(doc.get('date'))
            need(day is not None,
                 'owner-approval record carries no '
                 'parseable date (the date of the '
                 'owner message)')
            if day is not None:
                entry_date = _applicability_date(entry)
                if entry_date is not None:
                    need(day <= entry_date,
                         'owner approval is dated after '
                         'the stage entry — approval '
                         'precedes the seal')
            need(doc.get('film_sha256') in film
                 if film else _is_sha256(
                     doc.get('film_sha256')),
                 'owner-approval film_sha256 does not '
                 'match the exact film the owner viewed')
            if 'defects' in doc:
                need(isinstance(doc['defects'], list),
                     'owner-approval defects is not a '
                     'list')
    elif item == 'publish_scheduled':
        need(doc is not None
             and doc.get('kind') == 'youtube_upload_record',
             'evidence is not a youtube_upload_record '
             '— the upload tool\'s own record is the '
             'evidence, not a receipt about it')
        if doc is not None:
            need(isinstance(doc.get('video_id'), str)
                 and bool(doc['video_id'].strip()),
                 'upload record carries no video_id')
            need(doc.get('video_sha256') in film
                 and doc.get('checked_sha256')
                 == doc.get('video_sha256'),
                 'upload record video/checked hashes '
                 'do not bind the exact film packaged')
            need(doc.get('privacyStatus') == 'private',
                 'upload record privacyStatus is not '
                 'private — never upload directly as '
                 'public; scheduling is set-visibility')
            need(_is_sha256(doc.get('captions_sha256')),
                 'upload record binds no '
                 'captions_sha256 — captions verified '
                 'by read-back ride the upload record')
    elif item == 'studio_order':
        need(doc is not None
             and doc.get('kind')
             == 'youtube_studio_readback',
             'evidence is not a '
             'youtube_studio_readback — the API '
             'read-back record itself is the evidence')
        if doc is not None:
            need(isinstance(doc.get('video_id'), str)
                 and bool(doc['video_id'].strip()),
                 'studio read-back carries no video_id')
            need(isinstance(doc.get('title'), str)
                 and bool(doc['title'].strip()),
                 'studio read-back carries no title')
            need(doc.get('privacyStatus') in (
                'private', 'public'),
                 'studio read-back privacyStatus is '
                 + repr(doc.get('privacyStatus')))
            captions = doc.get('captions')
            need(isinstance(captions, list)
                 and any(isinstance(c, dict)
                         and str(c.get('language', ''))
                         .lower().startswith('en')
                         and c.get('trackKind') != 'asr'
                         for c in captions),
                 'studio read-back shows no serving '
                 'non-ASR English caption track')
            need(isinstance(doc.get('thumbnails'), dict)
                 and bool(doc['thumbnails']),
                 'studio read-back shows no thumbnails '
                 'serving on the video')
    return problems


def _line_typed_problems(stage, item, entry, base,
                         evidences, ep_num, record):
    """Typed-evidence problems for one done line tick.

    `evidences` is [(artifact, raw)]. Derived items
    bind the specialised validator's own artifact;
    the rest bind their producer/read-back artifact
    (_producer_problems)."""
    problems = []
    schemas = LINE_EVIDENCE_SCHEMAS[item]
    if item not in ('demand_evidence',
                    'competitor_transcripts_comments',
                    'claims_verified', 'sample_built',
                    'factual_pass', 'cold_review'):
        return ['item ' + item + ': ' + p for p in
                _producer_problems(
                    item, evidences, entry, base,
                    ep_num, record)]
    if len(evidences) != 1:
        return ['item ' + item + ' binds '
                + str(len(evidences)) + ' evidence '
                'files, not exactly one producer '
                'artifact']
    artifact, raw = evidences[0]
    # Derived items: the tick binds the specialised
    # validator's own artifact/record.
    if item == 'demand_evidence':
        bound = set()
        evidence = entry.get('demand_evidence')
        if isinstance(evidence, dict):
            for kind in ('autocomplete', 'trends',
                         'outlier'):
                binding = evidence.get(kind)
                if isinstance(binding, dict):
                    bound.add((binding.get('artifact'),
                               binding.get('sha256')))
        if bound and (artifact, _digest(raw)) not in bound:
            problems.append(
                'item demand_evidence evidence is not '
                'one of the T6 demand_evidence artifacts '
                'bound in the topic entry — the tick '
                'derives from the T6 record')
        doc = _line_json(raw)
        if doc is None or doc.get('schema') not in schemas:
            problems.append(
                'item demand_evidence evidence is not '
                'typed timeledger.gate1-*')
    elif item == 'competitor_transcripts_comments':
        bound = set()
        evidence = entry.get('comparison_evidence')
        if isinstance(evidence, dict):
            for row in evidence.get('competitors') or []:
                if not isinstance(row, dict):
                    continue
                for kind in ('transcript', 'comments'):
                    binding = row.get(kind)
                    if isinstance(binding, dict):
                        bound.add((binding.get('artifact'),
                                   binding.get('sha256')))
        if bound and (artifact, _digest(raw)) not in bound:
            problems.append(
                'item competitor_transcripts_comments '
                'evidence is not a transcript/comments '
                'artifact bound in the M1 '
                'comparison_evidence record — the tick '
                'derives from the M1 floor')
        elif not bound:
            doc = _line_json(raw)
            if doc is None or doc.get('schema') != \
                    'timeledger.comments.v1' \
                    or not doc.get('video_id') \
                    or not isinstance(
                        doc.get('comments'), list):
                problems.append(
                    'item competitor_transcripts_comments '
                    'evidence is not a typed '
                    'timeledger.comments.v1 artifact')
    elif item == 'claims_verified':
        binding = entry.get('claim_verification')
        if isinstance(binding, dict) and (
                artifact, _digest(raw)) != (
                binding.get('artifact'),
                binding.get('sha256')):
            problems.append(
                'item claims_verified evidence is not '
                'the X8 claim_verification artifact bound '
                'in the text_lock entry')
        doc = _line_json(raw)
        if doc is None or doc.get('schema') != schemas[0]:
            problems.append(
                'item claims_verified evidence is not '
                'typed ' + schemas[0])
    elif item == 'sample_built':
        doc = _line_json(raw)
        if doc is None or doc.get('schema') != schemas[0]:
            problems.append(
                'item sample_built evidence is not the '
                'typed ' + schemas[0])
        else:
            deliverable = entry.get('deliverable')
            cm = deliverable.get('completion_manifest') \
                if isinstance(deliverable, dict) else None
            if isinstance(cm, dict) and cm.get(
                    'sha256') != _digest(raw):
                problems.append(
                    'item sample_built manifest does not '
                    'match the deliverable '
                    'completion_manifest the D12 gate '
                    'consumes')
            if not isinstance(doc.get('windows'), list) \
                    or not doc['windows']:
                problems.append(
                    'item sample_built manifest records '
                    'no windows')
    elif item in ('factual_pass', 'cold_review'):
        key = 'factual_review' if item == 'factual_pass' \
            else 'cold_review'
        review = entry.get(key)
        if isinstance(review, dict) and \
                review.get('triage_sha256') != _digest(raw):
            problems.append(
                'item ' + item + ' evidence does not '
                'hash to the ' + key + ' triage_sha256 '
                '— the tick derives from the triage '
                'record')
        if not re.search(rb'ACCEPTED|REJECTED', raw):
            problems.append(
                'item ' + item + ' triage holds no '
                'ACCEPTED/REJECTED verdicts')
    return problems


def _line_checklist_errors(stage, entry, base=None,
                           record_path=None, ep_num=None, record=None):
    """The production-line checklist check (owner order,
    2026-12-10; docs/PRODUCTION-LINE.md).

    Era: LINE_CHECKLIST_FROM_EPISODE and later, judged on
    the record's episode identity; an identity-less entry
    is judged by its declared date against
    LINE_CHECKLIST_FROM_DATE and fails closed when it
    cannot prove a pre-line date. The stage
    entry carries line_checklist {item: tick} with
    exactly LINE_CHECKLIST_ITEMS[stage]; a tick is either
    {'status': 'done', 'evidence': {'artifact', 'sha256'}}
    naming a preserved packet file whose bytes hash to
    the bound value AND validate as that item's
    producer / read-back artifact (Batch 3: no
    agent-authored line receipt is evidence; see
    LINE_EVIDENCE_SCHEMAS; one file or hash ticking two
    items refuses; thumbnails_3 binds a list of three
    image-file bindings), or {'status': 'waived', 'register':
    row_id} standing on an applicable exceptions-register
    row (rule 'LINE:<stage>:<item>'). Anything else —
    missing checklist, missing/extra item, unticked,
    done without evidence, evidence absent or hash-false,
    waiver without an applicable row — refuses the seal.
    """
    if ep_num is not None:
        if ep_num < LINE_CHECKLIST_FROM_EPISODE:
            return []
    else:
        declared = _parse_date(entry.get('date')) \
            if isinstance(entry, dict) else None
        if declared is not None and declared < _parse_date(
                LINE_CHECKLIST_FROM_DATE):
            return []
    items = LINE_CHECKLIST_ITEMS.get(stage, ())
    prefix = "stage '" + stage + "' production line: "
    suffix = ((' — the record carries no parseable episode '
               'identity, so it cannot prove the pre-line '
               'exemption and fails closed;'
               if ep_num is None else ' — from episode '
               + str(LINE_CHECKLIST_FROM_EPISODE))
              + ' no stage seals until every checklist item '
              'is ticked done with hash-bound evidence or '
              'waived on a register row '
              '(docs/PRODUCTION-LINE.md)')
    checklist = entry.get('line_checklist') \
        if isinstance(entry, dict) else None
    if not isinstance(checklist, dict):
        return [prefix + 'the entry carries no '
                'line_checklist {' + ', '.join(items) + '}'
                + suffix]
    problems = []
    seen_artifacts = {}
    seen_shas = {}
    # Packet-wide duplicate evidence (verification
    # round-2 Batch 1): seed the seen sets from every
    # OTHER stage's done line ticks already in the
    # record, so the same artifact/sha cannot tick an
    # item in this stage and an item in another stage.
    # At record time the earlier stages are in the
    # record; at verify time all stages are, so a
    # cross-stage duplicate refuses from either side.
    if isinstance(record, dict):
        stages_map = record.get('stages')
        if isinstance(stages_map, dict):
            for other_stage, other_entry in \
                    stages_map.items():
                if other_stage == stage \
                        or not isinstance(other_entry, dict):
                    continue
                other_list = other_entry.get(
                    'line_checklist')
                if not isinstance(other_list, dict):
                    continue
                for other_item, other_tick in \
                        other_list.items():
                    if not isinstance(other_tick, dict) \
                            or other_tick.get(
                                'status') != 'done':
                        continue
                    ev = other_tick.get('evidence')
                    bindings = ev if isinstance(ev, list) \
                        else [ev]
                    qualified = (other_stage + ':'
                                 + str(other_item))
                    for binding in bindings:
                        if not isinstance(binding, dict):
                            continue
                        if isinstance(
                                binding.get('artifact'), str):
                            seen_artifacts.setdefault(
                                binding['artifact'], qualified)
                        if isinstance(
                                binding.get('sha256'), str):
                            seen_shas.setdefault(
                                binding['sha256'], qualified)
    receipt_docs = {}
    for item in items:
        tick = checklist.get(item)
        if not isinstance(tick, dict):
            problems.append('item ' + item + ' is unticked')
            continue
        status = tick.get('status')
        if status == 'done':
            evidence = tick.get('evidence')
            bindings = evidence if isinstance(
                evidence, list) else [evidence]
            evidences = []
            bad = False
            for binding in bindings:
                artifact = binding.get('artifact') \
                    if isinstance(binding, dict) else None
                path = _packet_file(base, artifact) \
                    if isinstance(artifact, str) else None
                if path is None:
                    problems.append(
                        'item ' + item + ' is ticked done '
                        'but its evidence ' + repr(artifact)
                        + ' is not a preserved packet file')
                    bad = True
                    continue
                raw = path.read_bytes()
                if binding.get('sha256') != _digest(raw):
                    problems.append(
                        'item ' + item + ' evidence '
                        'SHA-256 does not match the '
                        'preserved bytes')
                    bad = True
                    continue
                evidences.append((artifact, raw))
            if not bad and not evidences:
                # E19 defect: an empty evidence list ticked
                # done with no producer artifact at all
                # (thumbnails_3 sealed with zero thumbnails).
                problems.append(
                    'item ' + item + ' is ticked done but '
                    'binds no evidence file — absence is '
                    'never a pass')
            if not bad and evidences:
                # One file / one hash may not tick two
                # distinct items unless the sharing is
                # declared in LINE_SHARED_EVIDENCE with
                # its reason (empty today).
                qualified = stage + ':' + item
                for artifact, raw in evidences:
                    sha = _digest(raw)
                    for seen, key, label in (
                            (seen_artifacts, artifact,
                             'artifact'),
                            (seen_shas, sha, 'sha256')):
                        other = seen.get(key)
                        if other is not None \
                                and other != qualified \
                                and frozenset(
                                    (other, qualified)) \
                                not in LINE_SHARED_EVIDENCE \
                                and frozenset(
                                    (other.rsplit(':', 1)[-1],
                                     item)) \
                                not in LINE_SHARED_EVIDENCE:
                            problems.append(
                                'items ' + other + ' and '
                                + qualified + ' bind the '
                                'same evidence ' + label
                                + ' (' + str(key)[:64]
                                + ') — each item validates '
                                'its own producer artifact, '
                                'packet-wide across all '
                                'stages')
                        seen.setdefault(key, qualified)
                problems.extend(_line_typed_problems(
                    stage, item, entry, base, evidences,
                    ep_num, record))
                doc = _line_json(evidences[0][1])
                if doc is not None:
                    receipt_docs[item] = doc
        elif status == 'waived':
            rule = 'LINE:' + stage + ':' + item
            _row, probs, _errs = _applicable_rows(
                tick.get('register'), rule, record_path,
                stage, _applicability_date(entry))
            if probs:
                problems.append(
                    'item ' + item + ' claims a waiver '
                    'without an applicable register row '
                    '(rule ' + rule + ': '
                    + ', '.join(probs) + ')')
        else:
            problems.append(
                'item ' + item + ' status ' + repr(status)
                + " is neither 'done' nor 'waived'")
    for item in sorted(set(checklist) - set(items)):
        problems.append('unknown checklist item ' + item)
    publish = receipt_docs.get('publish_scheduled') or {}
    studio = receipt_docs.get('studio_order') or {}
    if publish.get('video_id') and studio.get('video_id') \
            and publish['video_id'] != studio['video_id']:
        problems.append(
            'studio_order video_id does not match '
            'publish_scheduled video_id — the Studio '
            'read-back is of a different upload')
    return [prefix + p + suffix for p in problems]


def catalogue_consistency_errors(catalogue,
                                 channel_read_back=None,
                                 today=None):
    """Consistency verdicts for the series catalogue
    (audit finding 8b; owner order, 2026-12-10;
    freshness extension, external verifier verdict
    2026-12-10; past-dated scheduled entries, verifier
    item 5, 2026-12-10).

    The catalogue is the EndCard gate's independent
    truth, maintained by hand at topic/publication; a
    stale edit (a published episode still heading the
    queue) certifies a wrong NEXT card. No episode
    numbers are hardcoded, so it stays true as the
    catalogue advances: published entries numbered
    1..N in order with unique topics and video ids;
    scheduled entries numbered consecutively after the
    published run, no scheduled/in-production topic
    already published (topic or alias) or queued, and
    no topic in two places at once; the queue
    non-empty (its head is the next unproduced
    episode), every queued topic carrying its card
    title.

    Freshness: internal consistency alone compares the
    catalogue to itself — E15 stayed 'scheduled' after
    it published and every internal check passed. When
    `channel_read_back` is supplied it is judged too:
    a mapping {video_id: status} (status 'published'/
    'public', 'scheduled', 'private', …; a value may
    also be a mapping carrying 'status'/'privacy')
    read back from the channel at publication
    verification (docs/RUNBOOK.md, publication
    verification). A published entry the read-back
    does not show as published, a channel-published
    video no published entry claims (the stale
    'scheduled' shape), and a scheduled/in-production
    entry whose video is already published are each
    flagged. channel_read_back=None means no read-back
    was performed and only the internal verdicts run —
    absence of a read-back is never itself a pass on
    freshness; the caller that claims freshness must
    supply the mapping (an empty mapping flags every
    published entry as missing).

    Past-dated scheduled entries (verifier item 5): a
    scheduled entry whose publish_date is before today
    is stale by the calendar alone — its publication
    day came and the catalogue never moved it — and
    flags even with no channel read-back supplied.
    `today` is injectable for testability (a date or
    ISO date string); the default is the real today.
    A scheduled entry with no parseable publish_date
    flags too: it cannot prove it is not past-dated.
    Publishing today is not past-dated.
    """
    if not isinstance(catalogue, dict):
        return ['series catalogue is not a JSON object']
    errors = []
    today_day = _parse_date(today) if today is not None \
        else date.today()
    if today_day is None:
        errors.append(
            'today parameter ' + repr(today) + ' is not a '
            'parseable date — past-dated scheduled '
            'entries cannot be judged from it')
    published = catalogue.get('published')
    queue = catalogue.get('queue')
    if not isinstance(published, list):
        errors.append('series catalogue published is not a list')
        published = []
    if not isinstance(queue, list) or not queue:
        errors.append('series catalogue queue is empty or not '
                      'a list — its head must name the next '
                      'unproduced episode')
        queue = queue if isinstance(queue, list) else []

    def norm(value):
        return re.sub(r'[^a-z0-9]+', ' ',
                      value.lower()).strip() \
            if isinstance(value, str) else ''

    published_names = {}
    seen_ids = {}
    for index, entry in enumerate(published, start=1):
        if not isinstance(entry, dict):
            errors.append('published entry ' + str(index)
                          + ' is not an object')
            continue
        if entry.get('n') != index:
            errors.append(
                'published entries must be numbered 1..N in '
                'order; entry ' + str(index) + ' carries n='
                + repr(entry.get('n')))
        topic = norm(entry.get('topic'))
        if not topic:
            errors.append('published entry ' + str(index)
                          + ' carries no topic')
        vid = entry.get('video_id')
        if not isinstance(vid, str) or not vid.strip():
            errors.append('published entry ' + str(index)
                          + ' (' + str(entry.get('topic'))
                          + ') carries no video_id')
        elif vid in seen_ids:
            errors.append('video_id ' + vid + ' is claimed by '
                          'published entries '
                          + str(seen_ids[vid]) + ' and '
                          + str(index))
        else:
            seen_ids[vid] = index
        for name in [entry.get('topic')] \
                + list(entry.get('aliases') or []):
            key = norm(name)
            if key:
                published_names.setdefault(key, index)
    seen_queue = {}
    for index, entry in enumerate(queue):
        if not isinstance(entry, dict):
            errors.append('queue entry ' + str(index)
                          + ' is not an object')
            continue
        topic = norm(entry.get('topic'))
        if not topic:
            errors.append('queue entry ' + str(index)
                          + ' carries no topic')
            continue
        if not isinstance(entry.get('card_title'), str) \
                or not entry['card_title'].strip():
            errors.append('queue entry ' + repr(entry.get('topic'))
                          + ' carries no card_title')
        if topic in published_names:
            errors.append(
                'queue entry ' + repr(entry.get('topic'))
                + ' is already published (published entry '
                + str(published_names[topic])
                + ') — a published episode in the queue '
                'makes the queue head stale')
        if topic in seen_queue:
            errors.append('queue topic '
                          + repr(entry.get('topic'))
                          + ' appears twice in the queue')
        seen_queue[topic] = index
    current = catalogue.get('in_production')
    if current is not None:
        if not isinstance(current, dict) \
                or not norm(current.get('topic')):
            errors.append('in_production carries no topic')
        else:
            topic = norm(current.get('topic'))
            if topic in published_names:
                errors.append(
                    'in_production topic '
                    + repr(current.get('topic'))
                    + ' is already published')
            if topic in seen_queue:
                errors.append(
                    'in_production topic '
                    + repr(current.get('topic'))
                    + ' still stands in the queue — the '
                    'queue head is then not the next '
                    'unproduced episode')
    scheduled = catalogue.get('scheduled')
    if scheduled is None:
        scheduled = []
    if not isinstance(scheduled, list):
        errors.append('series catalogue scheduled is not '
                      'a list')
        scheduled = []
    seen_scheduled = {}
    for offset, entry in enumerate(scheduled):
        want_n = len(published) + offset + 1
        if not isinstance(entry, dict):
            errors.append('scheduled entry ' + str(offset)
                          + ' is not an object')
            continue
        if entry.get('n') != want_n:
            errors.append(
                'scheduled entries must be numbered '
                'consecutively after the published run; '
                'entry ' + str(offset) + ' carries n='
                + repr(entry.get('n')) + ', expected '
                + str(want_n))
        publish_day = _parse_date(entry.get('publish_date'))
        if publish_day is None:
            errors.append(
                'scheduled entry '
                + repr(entry.get('topic'))
                + ' carries no parseable publish_date ('
                + repr(entry.get('publish_date'))
                + ') — it cannot prove it is not '
                'past-dated')
        elif today_day is not None \
                and publish_day < today_day:
            errors.append(
                'scheduled entry '
                + repr(entry.get('topic'))
                + ' publish_date ' + str(publish_day)
                + ' is before today ' + str(today_day)
                + ' — a scheduled entry whose publish '
                'date has passed is a stale catalogue '
                '(move it to published at publication '
                'verification, or correct the date)')
        topic = norm(entry.get('topic'))
        if not topic:
            errors.append('scheduled entry ' + str(offset)
                          + ' carries no topic')
            continue
        if topic in published_names:
            errors.append(
                'scheduled entry ' + repr(entry.get('topic'))
                + ' is already published (published entry '
                + str(published_names[topic]) + ') — a '
                'published episode still standing as '
                'scheduled is a stale catalogue')
        if topic in seen_queue:
            errors.append(
                'scheduled entry ' + repr(entry.get('topic'))
                + ' still stands in the queue')
        if topic in seen_scheduled:
            errors.append('scheduled topic '
                          + repr(entry.get('topic'))
                          + ' appears twice as scheduled')
        seen_scheduled[topic] = offset
        vid = entry.get('video_id')
        if isinstance(vid, str) and vid.strip() \
                and vid in seen_ids:
            errors.append(
                'video_id ' + vid + ' is claimed by '
                'published entry ' + str(seen_ids[vid])
                + ' and scheduled entry '
                + repr(entry.get('topic')))
    if isinstance(current, dict) \
            and current.get('n') is not None \
            and current.get('n') != len(published) \
            + len(scheduled) + 1:
        errors.append(
            'in_production carries n='
            + repr(current.get('n')) + ', expected '
            + str(len(published) + len(scheduled) + 1)
            + ' (after the published and scheduled runs)')
    if isinstance(current, dict) \
            and norm(current.get('topic')) in seen_scheduled:
        errors.append(
            'in_production topic '
            + repr(current.get('topic'))
            + ' also stands as scheduled')
    if channel_read_back is not None:
        if not isinstance(channel_read_back, dict):
            errors.append(
                'channel read-back is not a mapping '
                '{video_id: status} — freshness cannot '
                'be verified from it')
        else:
            def read_status(value):
                if isinstance(value, dict):
                    value = value.get('status') \
                        or value.get('privacy') \
                        or value.get('privacy_status')
                return value.strip().lower() \
                    if isinstance(value, str) else ''
            live = {vid for vid, value
                    in channel_read_back.items()
                    if read_status(value)
                    in ('published', 'public')}
            for entry in published:
                if not isinstance(entry, dict):
                    continue
                vid = entry.get('video_id')
                if isinstance(vid, str) and vid.strip() \
                        and vid not in live:
                    errors.append(
                        'published entry '
                        + str(entry.get('n')) + ' ('
                        + str(entry.get('topic')) + ', '
                        + vid + ') is not shown as '
                        'published by the channel '
                        'read-back — catalogue/channel '
                        'mismatch')
            for vid in sorted(live):
                if vid not in seen_ids:
                    errors.append(
                        'channel read-back shows ' + str(vid)
                        + ' published but no published '
                        'catalogue entry claims it — a '
                        'stale catalogue (an episode '
                        'published on the channel still '
                        'standing as scheduled or '
                        'unrecorded)')
            for label, entries in (
                    ('scheduled', scheduled),
                    ('in_production',
                     [current] if isinstance(current, dict)
                     else [])):
                for entry in entries:
                    if not isinstance(entry, dict):
                        continue
                    vid = entry.get('video_id')
                    if isinstance(vid, str) \
                            and vid in live:
                        errors.append(
                            label + ' entry '
                            + repr(entry.get('topic'))
                            + ' (' + vid + ') is already '
                            'published on the channel '
                            'read-back — move it to '
                            'published')
    if _parse_date(catalogue.get('updated')) is None:
        errors.append('series catalogue carries no parseable '
                      'updated date')
    return errors


def _factual_review_errors(record, entry, base=None):
    """The factual-review gate (root-fix batch 2, 2026-12-04;
    rule D16).

    A scene_sample entry of an episode whose TOPIC entry is
    dated on or after FACTUAL_REVIEW_FROM stands only with a
    structured factual_review record of the exact delivered
    file — the fresh-eyes factual viewer pass, hash-bound
    with the cold review's mechanism. The era keys to the
    topic entry: an episode begun before the rule (E14 and
    earlier) is never retro-blocked; a topic entry whose
    date cannot be parsed cannot prove it predates the
    rule, so the gate applies (fail closed).
    """
    topic = (record.get('stages') or {}).get('topic')
    # The era keys to the topic entry's DECLARED date — the
    # day the episode's topic work was recorded. (Other
    # gates key to their own entry's seal; this obligation
    # is a property of when the episode began, and a topic
    # entry always carries its declared date. The seal-based
    # applicability date is the fallback for a topic entry
    # whose declared date does not parse.) A record fragment
    # carrying no topic entry at all is judged by the sample
    # entry's own date — a production record always carries
    # its topic (stage order), so the fragment path is the
    # minimal-entry case only.
    topic_date = None
    if isinstance(topic, dict):
        topic_date = _parse_date(topic.get('date'))
        if topic_date is None:
            topic_date = _applicability_date(topic)
    if topic_date is None:
        topic_date = _applicability_date(entry)
    if not _era_reached(topic_date, FACTUAL_REVIEW_FROM,
                        _record_episode_number(record),
                        FACTUAL_REVIEW_FROM_EPISODE, none=True):
        return []
    rule = FACTUAL_REVIEW_RULE
    review = entry.get('factual_review')
    if not isinstance(review, dict):
        return ["stage 'scene_sample' must carry a "
                'factual_review record {file_sha256, routes, '
                'triage_ref}: the fresh-eyes factual viewer '
                'pass — a non-builder reading the delivered '
                'file against the locked text, claim ledger, '
                'series catalogue and queue — is required for '
                'episodes whose topic stage is dated on or '
                'after ' + FACTUAL_REVIEW_FROM +
                ' (docs/STAGE_RULES.md, ' + rule + ')']
    errors = []
    media_sha = None
    if base is not None:
        media_sha, _media_file = _json_media(base, entry)
    want_sha = media_sha if media_sha is not None \
        else entry.get('sha256')
    if review.get('file_sha256') != want_sha:
        errors.append(
            "stage 'scene_sample' factual_review.file_sha256 "
            'does not match ' +
            ('the media hash declared by the stage manifest'
             if media_sha is not None else
             "the stage artifact's recorded SHA-256") +
            ' — the factual pass must be on the exact '
            'delivered file, and a re-render invalidates it '
            '(docs/STAGE_RULES.md, ' + rule + ')')
    routes = review.get('routes')
    if (not isinstance(routes, list) or not routes
            or any(not isinstance(r, str) or not r.strip()
                   for r in routes)):
        errors.append(
            "stage 'scene_sample' factual_review.routes must "
            'list the route(s) that ran the fresh-eyes pass '
            '(docs/STAGE_RULES.md, ' + rule + ')')
    triage = review.get('triage_ref')
    if not isinstance(triage, str) or not triage.strip():
        errors.append(
            "stage 'scene_sample' factual_review.triage_ref "
            'must reference the recorded triage of every '
            'factual-pass finding (accepted / '
            'rejected-with-evidence) '
            '(docs/STAGE_RULES.md, ' + rule + ')')
    else:
        resolved = _resolve_triage(base, triage)
        if resolved is None:
            errors.append(
                "stage 'scene_sample' factual_review."
                "triage_ref '" + triage + "' does not resolve "
                'to an existing file (looked relative to the '
                'record directory and the repository root) — '
                'the triage receipt must be a real recorded '
                'file (docs/STAGE_RULES.md, ' + rule + ')')
        else:
            text = resolved.read_text(encoding='utf-8',
                                      errors='replace')
            if not re.search(r'ACCEPTED|REJECTED', text):
                errors.append(
                    "stage 'scene_sample' factual_review."
                    "triage_ref '" + triage + "' holds no "
                    'structured triage (no ACCEPTED / REJECTED '
                    'finding verdicts) — the receipt must '
                    'record the verdict and evidence per '
                    'finding (docs/STAGE_RULES.md, ' + rule +
                    ')')
            if 'sealed_on' in entry:
                digest = _digest(resolved.read_bytes())
                if review.get('triage_sha256') != digest:
                    errors.append(
                        "stage 'scene_sample' factual_review."
                        'triage_sha256 does not match the '
                        'triage file at ' + triage + ' — the '
                        'receipt stored in the record must be '
                        'the exact triage file '
                        '(docs/STAGE_RULES.md, ' + rule + ')')
    return errors


def _stills_review_errors(stage, entry, base=None, ep_num=None):
    """The stills-review gate (owner decision, 2026-11-23).

    A scene_sample / full_render entry dated on or after
    STILLS_REVIEW_CUTOFF stands only with a structured
    stills_review record of the assembled stills pack — the cold
    review that ran BEFORE the video render. Same fail-closed
    date logic as the cold-review gate: an unparseable entry date
    cannot prove it predates the gate, so the gate applies.

    Programme item (k): this cutoff DELIBERATELY stays
    date-keyed — E7 straddles it by design (its scene_sample,
    applicability 2026-11-23, is exempt; its full_render,
    2026-11-24, binds: the cutoff was set as the day after
    the decision precisely so the in-flight episode's two
    entries split), and any episode key would flip one of
    E7's two verdicts. The episode key reaches only the
    sample-path removal below, whose era E7 predates under
    both keys.
    """
    rule = STILLS_REVIEW_RULES[stage]
    entry_date = _applicability_date(entry)
    if (entry_date is not None
            and entry_date < _parse_date(STILLS_REVIEW_CUTOFF)):
        return []
    if stage == 'scene_sample' \
            and _sample_web_review_removed(entry, ep_num=ep_num):
        # Programme item (m): the stills pack's web review
        # at the sample stage is removed with the samples
        # review (the pack is still assembled and measured
        # by the deterministic stills/preflight machinery
        # before the cut). Its web review binds at the
        # full_render stage (F8), untouched at every date.
        return []
    review = entry.get('stills_review')
    if not isinstance(review, dict):
        return ["stage '" + stage + "' must carry a stills_review record "
                '{pack_ref, pack_sha256, routes, triage_ref, muted_probe}: '
                'a cold review of the assembled stills pack is required '
                'before the video render (docs/STAGE_RULES.md, ' +
                rule + ')']
    errors = []
    pack = review.get('pack_ref')
    if not isinstance(pack, str) or not pack.strip():
        errors.append(
            "stage '" + stage + "' stills_review.pack_ref must reference "
            'the assembled stills pack file (docs/STAGE_RULES.md, ' +
            rule + ')')
    else:
        resolved = _resolve_triage(base, pack)
        if resolved is None:
            errors.append(
                "stage '" + stage + "' stills_review.pack_ref '" + pack +
                "' does not resolve to an existing file (looked relative "
                'to the record directory and the repository root) — the '
                'pack must be a real recorded file '
                '(docs/STAGE_RULES.md, ' + rule + ')')
        elif review.get('pack_sha256') != _digest(resolved.read_bytes()):
            errors.append(
                "stage '" + stage + "' stills_review.pack_sha256 does "
                'not match the pack file at ' + pack + ' — the review '
                'must be of the exact assembled pack, and a changed '
                'shot list or still invalidates it '
                '(docs/STAGE_RULES.md, ' + rule + ')')
    routes = review.get('routes')
    flip_era = ep_num is not None and ep_num >= AUDIT_SEAL_FROM_EPISODE
    if (not isinstance(routes, list) or not routes
            or any(not isinstance(r, str) or not r.strip()
                   for r in routes)
            or (not flip_era and STILLS_REVIEW_ROUTE not in routes)):
        errors.append(
            "stage '" + stage + "' stills_review.routes must list the "
            'independent routes that actually ran'
            + ('' if flip_era else
               ' and include ' + "'" + STILLS_REVIEW_ROUTE + "'"
               ' (the Gemini web route is mandatory pre-flip)')
            + ' (docs/STAGE_RULES.md, ' + rule + ')')
    triage = review.get('triage_ref')
    if not isinstance(triage, str) or not triage.strip():
        errors.append(
            "stage '" + stage + "' stills_review.triage_ref must "
            'reference the recorded triage of every stills-review '
            'finding (accepted / rejected-with-evidence) '
            '(docs/STAGE_RULES.md, ' + rule + ')')
    else:
        resolved = _resolve_triage(base, triage)
        if resolved is None:
            errors.append(
                "stage '" + stage + "' stills_review.triage_ref '" +
                triage + "' does not resolve to an existing file "
                '(looked relative to the record directory and the '
                'repository root) — the triage receipt must be a real '
                'recorded file (docs/STAGE_RULES.md, ' + rule + ')')
        else:
            text = resolved.read_text(encoding='utf-8', errors='replace')
            if not re.search(r'ACCEPTED|REJECTED', text):
                errors.append(
                    "stage '" + stage + "' stills_review.triage_ref '" +
                    triage + "' holds no structured triage (no ACCEPTED "
                    '/ REJECTED finding verdicts) — the receipt must '
                    'record the verdict and evidence per finding '
                    '(docs/STAGE_RULES.md, ' + rule + ')')
            if 'sealed_on' in entry:
                digest = _digest(resolved.read_bytes())
                if review.get('triage_sha256') != digest:
                    errors.append(
                        "stage '" + stage + "' stills_review."
                        'triage_sha256 does not match the triage file '
                        'at ' + triage + ' — the receipt stored in the '
                        'record must be the exact triage file '
                        '(docs/STAGE_RULES.md, ' + rule + ')')
    probe = review.get('muted_probe')
    if not isinstance(probe, dict):
        errors.append(
            "stage '" + stage + "' stills_review.muted_probe must "
            'record the muted-viewer probe {questions, results} — one '
            'reading per key-frame question (docs/STAGE_RULES.md, ' +
            rule + ')')
    else:
        questions = probe.get('questions')
        results = probe.get('results')
        if not isinstance(questions, int) or isinstance(questions, bool) \
                or questions < 0:
            errors.append(
                "stage '" + stage + "' stills_review.muted_probe."
                'questions must be the count of key-frame questions '
                'in the pack (docs/STAGE_RULES.md, ' + rule + ')')
        if not isinstance(results, list):
            errors.append(
                "stage '" + stage + "' stills_review.muted_probe."
                'results must list one reading per question '
                '(docs/STAGE_RULES.md, ' + rule + ')')
        else:
            if isinstance(questions, int) \
                    and not isinstance(questions, bool) \
                    and len(results) != questions:
                errors.append(
                    "stage '" + stage + "' stills_review.muted_probe "
                    'records ' + str(len(results)) + ' readings for ' +
                    str(questions) + ' questions — every key-frame '
                    'question must carry a recorded reading '
                    '(docs/STAGE_RULES.md, ' + rule + ')')
            for item in results:
                if not isinstance(item, dict) \
                        or not isinstance(item.get('qid'), str) \
                        or not item.get('qid').strip() \
                        or item.get('verdict') not in STILLS_PROBE_VERDICTS:
                    errors.append(
                        "stage '" + stage + "' stills_review."
                        'muted_probe has a malformed result entry: ' +
                        json.dumps(item, ensure_ascii=False,
                                   sort_keys=True) +
                        ' (docs/STAGE_RULES.md, ' + rule + ')')
                elif item['verdict'] == 'mismatch' \
                        and not (isinstance(item.get('note'), str)
                                 and item['note'].strip()):
                    errors.append(
                        "stage '" + stage + "' stills_review."
                        "muted_probe result '" + item['qid'] + "' is a "
                        'mismatch without a triage note — a mismatch '
                        'is a triage item and must carry its '
                        'disposition (docs/STAGE_RULES.md, ' + rule + ')')
    # Pack containment + muted-probe cross-check (R6-F19 and
    # R4-A/R5-#4): when the pack file and the files committed
    # beside it are present, the pack's own recorded hashes are
    # re-verified against them, and the probe's questions are
    # cross-checked against the pack's own questions — a probe
    # question or result the pack does not contain fails.
    if base is not None and isinstance(pack, str) and pack.strip():
        pack_path = _resolve_triage(base, pack)
        pack_data = None
        if pack_path is not None:
            try:
                pack_data = json.loads(pack_path.read_text(
                    encoding='utf-8'))
            except (OSError, ValueError):
                pack_data = None
            if pack_data is None:
                # v2.11 (Class M1, F-10): the pack file is
                # present (and hash-bound above) but cannot be
                # parsed, so the sheet/questions cross-checks
                # below cannot run — INCOMPLETE, not a silent
                # skip.
                errors.append(_check_runner().incomplete_marker(
                    "stage '" + stage + "' stills pack at " + pack
                    + ' is not parseable JSON, so the pack '
                    'cross-checks could not run (v2.11, Class '
                    'M1, F-10)'))
        if isinstance(pack_data, dict):
            sheets = pack_data.get('sheets')
            if isinstance(sheets, list):
                for sheet in sheets:
                    if isinstance(sheet, dict) \
                            and isinstance(sheet.get('file'), str) \
                            and isinstance(sheet.get('sha256'), str):
                        cand = pack_path.parent / sheet['file']
                        if cand.is_file() \
                                and _digest(cand.read_bytes()) \
                                != sheet['sha256']:
                            errors.append(
                                "stage '" + stage + "' stills pack "
                                'sheet ' + sheet['file'] +
                                ' has changed since the pack recorded '
                                'its SHA-256 (sheets[].sha256 '
                                'mismatch) — the reviewed pack must '
                                'be the committed pack '
                                '(docs/STAGE_RULES.md, ' + rule + ')')
            qpath = None
            qfile = pack_data.get('questions_file')
            if isinstance(qfile, str):
                cand = pack_path.parent / qfile
                if cand.is_file():
                    qpath = cand
            qsha = pack_data.get('questions_sha256')
            if qpath is not None and isinstance(qsha, str) \
                    and _digest(qpath.read_bytes()) != qsha:
                errors.append(
                    "stage '" + stage + "' stills pack "
                    'questions file ' + str(qfile) +
                    ' has changed since the pack recorded its '
                    'SHA-256 (questions_sha256 mismatch) '
                    '(docs/STAGE_RULES.md, ' + rule + ')')
            qids = None
            qlist = pack_data.get('questions')
            if isinstance(qlist, list):
                qids = [i.get('qid') for i in qlist
                        if isinstance(i, dict)]
            elif qpath is not None:
                try:
                    qdata = json.loads(qpath.read_text(
                        encoding='utf-8'))
                except (OSError, ValueError):
                    qdata = None
                if qdata is None:
                    # v2.11 (Class M1, F-11): the pack's
                    # questions file is present but unreadable,
                    # so the muted-probe cross-check cannot
                    # run — INCOMPLETE, not a silent skip.
                    errors.append(
                        _check_runner().incomplete_marker(
                            "stage '" + stage + "' stills pack "
                            'questions file ' + str(qfile)
                            + ' is not parseable JSON, so the '
                            'muted-probe cross-check could not '
                            'run (v2.11, Class M1, F-11)'))
                if isinstance(qdata, dict) \
                        and isinstance(qdata.get('questions'), list):
                    qids = [i.get('qid')
                            for i in qdata['questions']
                            if isinstance(i, dict)]
            if qids is not None and isinstance(probe, dict):
                pcount = probe.get('questions')
                if isinstance(pcount, int) \
                        and not isinstance(pcount, bool) \
                        and pcount != len(qids):
                    errors.append(
                        "stage '" + stage + "' stills_review."
                        'muted_probe records ' + str(pcount) +
                        ' questions but the pack itself holds ' +
                        str(len(qids)) + ' — the probe must cover '
                        "the pack's own questions "
                        '(docs/STAGE_RULES.md, ' + rule + ')')
                presults = probe.get('results')
                if isinstance(presults, list):
                    for item in presults:
                        if isinstance(item, dict) \
                                and item.get('qid') not in qids:
                            errors.append(
                                "stage '" + stage + "' stills_review."
                                "muted_probe result '" +
                                str(item.get('qid')) + "' is not a "
                                'question in the pack — a probe '
                                'reading must answer a question the '
                                'pack contains (docs/STAGE_RULES.md, '
                                + rule + ')')
    return errors


def _na_register_errors(stage, rule, item, entry, record_path=None):
    """A governed 'na' stands only on a matching register row.

    The attestation names the row in its 'register' field; the
    row must exist, cover the same rule, and be unexpired on the
    entry's applicability date — the waiver discipline, applied
    to 'na' (شورا decision, 2026-11-24; R5-#6).
    """
    wid = item.get('register')
    if not isinstance(wid, str) or not wid.strip():
        return ["stage '" + stage + "' attestation " + rule +
                " is 'na' without naming an exceptions register row" +
                " ('register': <row id>) — from 2026-11-24 a bare "
                'reason no longer suffices (docs/STAGE_RULES.md)']
    # v2.11 Batch 17 (B17-2a): applicability is judged by the
    # one authority, _applicable_rows — the 'na' check gains
    # the record-path and stage scoping it previously skipped
    # (red-team Opus F1/F2: one cross-record row excused any
    # stage's 'na'). This consumer renders its own messages.
    row, problems, errors = _applicable_rows(
        wid, rule, record_path, stage, _applicability_date(entry))
    if errors:
        return ["stage '" + stage + "' attestation " + rule +
                " is 'na' on register row " + wid +
                ' but the exceptions register is defective: ' +
                '; '.join(errors)]
    if row is None:
        return ["stage '" + stage + "' attestation " + rule +
                " is 'na' on register row " + wid +
                ', which has no row in the exceptions register']
    out = []
    if 'rule' in problems:
        out.append("stage '" + stage + "' attestation " + rule +
                   " is 'na' on register row " + wid +
                   ', which covers rule ' + str(row.get('rule')) +
                   ', not ' + rule)
    if 'no_record_path' in problems:
        out.append("stage '" + stage + "' attestation " + rule +
                   " is 'na' on register row " + wid +
                   ' but the check was invoked without the '
                   "record's path, so the row's record and stage "
                   'scoping cannot be established — an \'na\' '
                   'claim without a record path fails closed '
                   '(v2.11 Batch 17, B17-2)')
    else:
        relpath = _record_relpath(record_path)
        row_path, row_stage = _row_path_stage(row.get('path'))
        if 'stage' in problems:
            out.append("stage '" + stage + "' attestation " + rule +
                       " is 'na' on register row " + wid +
                       ', which is scoped to the ' +
                       str(row_stage) + ' stage only, not ' + stage +
                       ' (v2.11 Batch 17, B17-2)')
        if 'path' in problems:
            out.append("stage '" + stage + "' attestation " + rule +
                       " is 'na' on register row " + wid +
                       ', whose register row names ' + row_path +
                       ', not this record (' + str(relpath) +
                       ') — a register row excuses only the '
                       'record it names (v2.11 Batch 17, B17-2)')
    if 'no_date' in problems or 'expiry' in problems:
        out.append("stage '" + stage + "' attestation " + rule +
                   " is 'na' on register row " + wid +
                   ', which is expired or untestable on the '
                   "entry's applicability date")
    return out


def _bound_preflight(entry, base, rule, no_binding_text):
    """Resolve the preflight record bound into a scene_sample
    entry — the binding D6 and D15 both read (the entry's
    ``preflight`` {artifact, sha256}, or a ``preflight_record``
    binding inside the scene-sample record's own JSON).

    Returns (preflight, errors): the parsed record and no
    errors, or None and the rule's BLOCKED errors — a missing
    binding, an unresolvable or changed file, or unreadable
    JSON all fail closed, worded for `rule`.
    """
    blocked = ["stage 'scene_sample' " + rule + " is BLOCKED: "]
    binding = entry.get('preflight')
    if not isinstance(binding, dict) and base is not None:
        rel = entry.get('artifact')
        if isinstance(rel, str) and rel.endswith('.json'):
            try:
                data = json.loads(_artifact_path(base, rel).read_text(
                    encoding='utf-8'))
            except (OSError, ValueError):
                data = None
            if isinstance(data, dict):
                for key in ('preflight_record', 'preflight'):
                    if isinstance(data.get(key), dict):
                        binding = data[key]
                        break
    if not isinstance(binding, dict):
        return None, [blocked[0] + no_binding_text]
    ref = (binding.get('artifact') or binding.get('file')
           or binding.get('ref'))
    want = binding.get('sha256')
    if not isinstance(ref, str) or not ref.strip() \
            or not isinstance(want, str):
        return None, [blocked[0] + 'the preflight binding must record '
                      '{artifact, sha256} (docs/STAGE_RULES.md, '
                      + rule + ')']
    resolved = _resolve_triage(base, ref) if base is not None else None
    if resolved is None:
        return None, [blocked[0] + "the bound preflight record '" + ref +
                      "' does not resolve to an existing file "
                      '(docs/STAGE_RULES.md, ' + rule + ')']
    if _digest(resolved.read_bytes()) != want:
        return None, ["stage 'scene_sample' " + rule +
                      ': the preflight record at ' + ref +
                      ' has changed since it was bound (SHA-256 '
                      'mismatch) (docs/STAGE_RULES.md, ' + rule + ')']
    try:
        # v2.9 (harvest-7 audit-5 C-F6): duplicate keys are
        # refused — a record whose text shows one verdict and
        # whose parsed body (last key wins) seals on another
        # is not a record.
        preflight = json.loads(
            resolved.read_text(encoding='utf-8'),
            object_pairs_hook=_no_dup_keys)
    except ValueError:
        return None, [blocked[0] + 'the preflight record at ' + ref +
                      ' is not readable JSON (docs/STAGE_RULES.md, '
                      + rule + ')']
    if not isinstance(preflight, dict):
        return None, [blocked[0] + 'the preflight record at ' + ref +
                      ' is not a JSON record (docs/STAGE_RULES.md, '
                      + rule + ')']
    return preflight, []


def _no_dup_keys(pairs):
    """json object_pairs_hook refusing duplicate keys (v2.9,
    C-F6): the parsed body must be the record a reader sees."""
    obj = {}
    for k, val in pairs:
        if k in obj:
            raise ValueError('duplicate key ' + repr(k))
        obj[k] = val
    return obj


def public_override_notes(record, base=None):
    """Human-readable lines naming every loud override bound
    to this record's scene_sample preflight — printed by the
    check/verify commands so an override is never silent
    (v2.9, item 10; H6 made overrides append-only and bound,
    this makes them visible at read time too)."""
    entry = (record.get('stages') or {}).get('scene_sample') \
        if isinstance(record, dict) else None
    if not isinstance(entry, dict):
        return []
    binding = entry.get('preflight')
    want = binding.get('sha256') if isinstance(binding, dict) \
        else None
    if want is None:
        return []
    lines = []
    for row in _load_overrides(base):
        if isinstance(row, dict) and row.get('gate') == 'D6' \
                and row.get('preflight_sha256') == want:
            exc = row.get('excuses')
            scope = ('excuses: ' + ', '.join(str(x) for x in exc)) \
                if isinstance(exc, list) and exc else \
                'excuses: NONE — this row excuses no reason key'
            lines.append('OVERRIDE (loud): gate '
                         + str(row.get('gate')) + ' by '
                         + str(row.get('by')) + ' on '
                         + str(row.get('date')) + ' — '
                         + str(row.get('reason')) + ' [' + scope
                         + ']')
    # Lean release contract (2026-12-06): advisory layer
    # verdicts are printed at read time too, so a non-PASS
    # verdict the seal read as advisory is never silent.
    preflight, _errs = _bound_preflight(
        entry, base, 'D6', 'the stage entry binds no '
        'preflight record')
    if isinstance(preflight, dict):
        layers = preflight.get('layers')
        layers = layers if isinstance(layers, dict) else {}
        for name in ('validator', 'face_overlap',
                     'zoom_framing'):
            verdict = layers.get(name)
            if verdict is None \
                    or str(verdict).upper() == 'PASS':
                continue
            marking = _advisory_marking(preflight, name)
            if marking is None:
                continue
            covers = True
            if name == 'face_overlap':
                covers = _face_advisory_covers(preflight,
                                               marking)
            elif name == 'zoom_framing':
                covers = _zoom_advisory_covers(preflight,
                                               marking)
            if covers:
                lines.append(
                    'ADVISORY (' + LEAN_RELEASE_CONTRACT
                    + '): preflight layer ' + name + ' reports '
                    + str(verdict) + ' with '
                    + str(len(marking.get('findings') or []))
                    + ' finding(s) recorded in the bound '
                    'preflight record — non-blocking under '
                    'the lean release contract')
    return lines


def _d6_machine_errors(entry, base=None, narration_sha256=None,
                       record_path=None, episode=None,
                       already_sealed=False):
    """D6 as a machine rule (شورا decision, 2026-11-24; R5-#8).

    For governed scene_sample entries the text-hold verdict is
    read from the preflight window-gate results bound into the
    stage record's artifact chain: the entry binds the preflight
    record (``preflight`` {artifact, sha256} on the entry, or a
    ``preflight_record`` binding inside the scene-sample
    record's own JSON), and the preflight record carries
    ``window_gates.text_hold`` {status, min_margin_s,
    violations}. A missing binding, a missing window_gates
    section, or a non-PASS verdict is BLOCKED — fail closed.
    Grandfathered entries return [] here and carry D6 as an
    attestation instead.
    """
    if not _is_governed(entry):
        return []
    preflight, errors = _bound_preflight(
        entry, base, 'D6',
        'the stage entry binds no preflight '
        'record, so no window-gate hold verdict exists to '
        'read — D6 is a machine rule from 2026-11-24 and '
        'cannot be attested (docs/STAGE_RULES.md, D6)')
    if errors:
        return errors
    gates = preflight.get('window_gates')
    if not isinstance(gates, dict) \
            or not isinstance(gates.get('text_hold'), dict):
        return ["stage 'scene_sample' D6 is BLOCKED: "
                'the bound preflight record carries '
                'no window_gates.text_hold section — the hold '
                'verdict cannot be read (docs/STAGE_RULES.md, D6)']
    hold = gates['text_hold']
    errors = []
    # v2.11 (Class M1, F-42): NOT_APPLICABLE is a verdict the
    # runner derives from the stage data (the gate's subject
    # is absent from the episode) — the seal accepts it
    # exactly like PASS. INCOMPLETE (subject present, nothing
    # measured) refuses, like any non-PASS.
    if str(hold.get('status')).upper() not in (
            'PASS', 'NOT_APPLICABLE'):
        errors.append(
            "stage 'scene_sample' D6: the preflight text_hold gate "
            'reports ' + str(hold.get('status')) +
            ', not PASS — every on-screen text must hold fully '
            'revealed for at least its reading time '
            '(docs/STAGE_RULES.md, D6)')
    violations = hold.get('violations')
    if isinstance(violations, list) and violations:
        errors.append(
            "stage 'scene_sample' D6: the preflight text_hold gate "
            'records ' + str(len(violations)) + ' violation(s): ' +
            '; '.join(str(v) for v in violations[:3]) +
            ' (docs/STAGE_RULES.md, D6)')
    margin = hold.get('min_margin_s')
    if margin is not None and (not isinstance(margin, (int, float))
                               or isinstance(margin, bool)
                               or margin < 0):
        errors.append(
            "stage 'scene_sample' D6: the preflight text_hold "
            'min_margin_s is ' + str(margin) +
            ' — the tightest hold margin cannot be negative '
            '(docs/STAGE_RULES.md, D6)')
    # v2.9 (item 11; harvest-7 audit-3 #3, audit-4 F2): EVERY
    # required window gate's PASS is enforced here, not
    # text_hold's alone — first_reveal / plate_lead /
    # count_window / band_draw verdicts used to be enforced
    # by nothing (presence + re-derivation agreement only).
    for gate in D6_GATE_MANIFEST['required_window_gates']:
        if gate == 'text_hold':
            continue
        section = gates.get(gate)
        if not isinstance(section, dict):
            continue  # a missing section is BLOCKED by the
            # trust check below, not silently passed here
        if str(section.get('status')).upper() not in (
                'PASS', 'NOT_APPLICABLE'):
            errors.append(
                "stage 'scene_sample' D6: the preflight "
                + gate + ' gate reports '
                + str(section.get('status')) + ', not PASS '
                '(docs/STAGE_RULES.md, D6)')
        gv = section.get('violations')
        if isinstance(gv, list) and gv:
            errors.append(
                "stage 'scene_sample' D6: the preflight "
                + gate + ' gate records ' + str(len(gv))
                + ' violation(s) (docs/STAGE_RULES.md, D6)')
    # v2.7 trust model (C-RT04 + Group H): the record must be
    # tied to real inputs by hash, carry an intact self-hash and
    # the full required-gate manifest; current (receipt-bearing)
    # records are additionally verified against the executed
    # code/config and RE-DERIVED. A hand-written record with the
    # right shape satisfies none of this.
    blocked, fails, _notes = _d6_trust_errors(
        entry, base, preflight, narration_sha256=narration_sha256,
        record_path=record_path, episode=episode,
        already_sealed=already_sealed)
    errors.extend(blocked)
    errors.extend(fails)
    return errors


# --- v2.7 Group H: the trust model (شورا decision, 2026-11-25) ---
# H1/H2: the frozen required-gate manifest lives HERE, in code —
# the seal learns what is required from this manifest, never
# from the records it validates. Cheap deterministic gates are
# RE-DERIVED at seal time and their stored results are not
# evidence; receipts cover only the layers that cannot be
# recomputed in-process, and a receipt binds the executed tool
# files + the resolved gate config + the git state it ran from.
D6_GATE_MANIFEST = {
    'required_window_gates': ('text_hold', 'plate_lead',
                              'first_reveal', 'count_window',
                              'band_draw'),
    'rederive': ('window_gates',),
    'receipt_layers': ('validator', 'layout', 'geometry',
                       'word_sync', 'assembly', 'stills_pack',
                       'band_fit'),
    'receipt_tools': ('still_preflight.py', 'window_gates.py',
                      'validate_shotlist.py', 'word_sync_audit.py',
                      'build_stills_pack.py', 'measure_text_block.py',
                      'build_manifest.mjs', 'layout.mjs',
                      'asset_mix.py', 'narration_assembly.py'),
}


# --- Lean release contract (شورا decision, 2026-12-06) ---
# Six checks block a release: claim binding, the licence
# record, design-time framing, word-sync, render integrity
# and the final-film viewing. Everything else is advisory —
# executed and reported, never blocking. The face/framing
# layers the calibration proved miscalibrated against
# shipped, owner-approved episodes (round 9: the calibrated
# zoom layer still reports 20 violations on E14's approved
# shotlist) are that advisory class: the preflight writer
# records their REAL verdicts and their findings under an
# `advisory` section naming this contract, and the seal
# reads a non-PASS verdict on such a layer as an advisory
# finding — reported, never a refusal — only when the
# marking validates in lean_contract.py (the one
# definition the seal and the render path share).
# Every other layer's verdict
# keeps its full force. A marking that names another
# contract, carries no findings, or (for the validator)
# lists a finding the focal/face audit did not stamp
# excuses nothing: the validator is advisory ONLY through
# its focal/face audit, so a validator failure on claim
# binding, licences or contracts stays blocking.
# The advisory predicate itself lives in the frozen
# tools (lean_contract.py) — the ONE definition both
# the seal and the render path (render_chunks' B17-1
# preflight-record check) apply. Loaded lazily through
# the same frozen-tools path pattern as the check runner
# below, and cached: the seal never re-defines the
# predicate, so the two consumers cannot drift apart
# again (from c7bb683 the seal excused advisory layers
# while the render path kept refusing them, which
# blocked the E15 Gate 5 smoke). The wrappers keep the
# seal's call sites — and the tests' — unchanged.
_LEAN_CONTRACT = None


def _lean_contract():
    global _LEAN_CONTRACT
    if _LEAN_CONTRACT is None:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            'lean_contract',
            _frozen_tools_dir() / 'lean_contract.py')
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _LEAN_CONTRACT = mod
    return _LEAN_CONTRACT


def _advisory_marking(preflight, layer):
    """The validated lean-contract advisory marking for
    `layer` in a bound preflight record, or None — see
    lean_contract.advisory_marking for the definition."""
    return _lean_contract().advisory_marking(
        preflight, layer)


def _face_advisory_covers(preflight, marking):
    """Whether a face_overlap advisory marking's findings
    account for the record's OWN face_check content —
    see lean_contract.face_advisory_covers."""
    return _lean_contract().face_advisory_covers(
        preflight, marking)


def _zoom_advisory_covers(preflight, marking):
    """Whether a zoom_framing advisory marking's findings
    account for the record's OWN zoom section — see
    lean_contract.zoom_advisory_covers."""
    return _lean_contract().zoom_advisory_covers(
        preflight, marking)


def _frozen_tools_dir():
    return (Path(__file__).resolve().parents[3]
            / 'FROZEN_FORMAT_V1' / 'tools')


# The contract identity the seal's notes name — read
# from the shared module, so the string has one
# definition too. Assigned here, after _frozen_tools_dir
# exists: lean_contract.py is a pure stdlib module with
# no side effects, and every use below is inside a
# function body resolved at call time.
LEAN_RELEASE_CONTRACT = _lean_contract().LEAN_RELEASE_CONTRACT
ADVISORY_LAYERS = _lean_contract().ADVISORY_LAYERS
FOCAL_AUDIT_STAMPS = _lean_contract().FOCAL_AUDIT_STAMPS


_CHECK_RUNNER = None


def _check_runner():
    """The shared check runner (v2.11, Class M1): the status
    model every checker in the format speaks — a check that
    cannot run or measured nothing is INCOMPLETE, never a
    silent pass. Loaded lazily through the same frozen-tools
    path pattern as the other cross-tree imports, and cached:
    every consumer in the repo resolves the ONE runner file.
    Its INCOMPLETE marker helpers ride this core's plain
    error-string lists: the seal refuses a list carrying a
    marker exactly as it refuses a list carrying errors."""
    global _CHECK_RUNNER
    if _CHECK_RUNNER is None:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            'check_runner', _frozen_tools_dir() / 'check_runner.py')
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _CHECK_RUNNER = mod
    return _CHECK_RUNNER


def _frozen_src_dir():
    return (Path(__file__).resolve().parents[3]
            / 'FROZEN_FORMAT_V1' / 'src')


def _resolve_receipt_tool(tools_dir, src_dir, name):
    """THE canonical receipt-tool resolution (migration
    step 4, hardening H2): a receipt-bound tool name
    resolves tools-dir-first, falling back to the src dir —
    the rule the D6 trust loop has always applied. Every
    consumer that hashes or compares a receipt-bound tool
    (the trust loop, the staleness surface check, any
    future binding check) resolves through THIS function,
    so two checks can never disagree about which file a
    name means. A planted tools/<name> shadow is therefore
    the file EVERY check sees — it can never hide behind a
    src/ path another check preferred. Returns the resolved
    Path, or None when the name exists in neither dir."""
    p = tools_dir / name
    if p.is_file():
        return p
    p = src_dir / name
    if p.is_file():
        return p
    return None


_CATALOGUE_CHECK = None


def _catalogue_check():
    """The series-catalogue module (round 4, E-F): loaded
    lazily through the frozen-tools path pattern (as
    _seal_key) and cached — the recorder's production
    marking and the catalogue's own tools share the one
    implementation."""
    global _CATALOGUE_CHECK
    if _CATALOGUE_CHECK is None:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            'catalogue_check',
            _frozen_tools_dir() / 'catalogue_check.py')
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _CATALOGUE_CHECK = mod
    return _CATALOGUE_CHECK


#: Round 4, E-F: topic stages recorded on/after this
#: date must mark their episode in production in the
#: series catalogue as part of the record (the
#: catalogue_topic / catalogue_path arguments are
#: mandatory, not optional). The date is the day after
#: this round landed; every earlier episode's topic
#: stage stands as recorded.
PRODUCTION_CATALOGUE_FROM = '2026-12-06'
#: Programme item (k): the episode key — E15 is the
#: first episode whose topic stage must carry the
#: production marking (every earlier topic stage
#: predates the date too).
PRODUCTION_CATALOGUE_FROM_EPISODE = 15


#: Verification round 2, item 10: from this episode the
#: full_render seal requires the audio-denylist scan's
#: PASS verdict in the bound preflight record (absence
#: is INCOMPLETE). E14's record reports NO_AUDIO and is
#: grandfathered by this key. Round 6: the date half of
#: the pair (the day the rule landed) — the identity-
#: less fallback every sibling episode-15 mechanism
#: carries; without it an unparseable slug skipped the
#: requirement at any date.
AUDIO_SEAL_FROM = '2026-12-05'
AUDIO_SEAL_FROM_EPISODE = 15


def _episode_number_of_slug(slug):
    """Shared parser (episode_slug.py): the seal and the
    upload route must read one identity from a slug."""
    return _shared_episode_number_of_slug(slug)


def _record_episode_number(record):
    """The episode number the state record's own slug
    declares ('e15-bank-holiday' -> 15), or None."""
    return _episode_number_of_slug((record or {}).get('episode'))


def _era_reached(day, from_date, ep_num, from_episode, none):
    """Whether an entry stands in an era's territory
    (programme item (k): era re-keying).

    Era activations key to the EPISODE NUMBER whenever
    the record carries an episode identity (its own
    ``episode`` slug): `ep_num` is that number and the
    verdict is ``ep_num >= from_episode``. The calendar
    date remains only as the fallback for records that
    carry no episode identity (the pre-system records
    and fragment records): the verdict is then the date
    comparison the mechanism has always made, and an
    undatable entry yields `none` — the polarity that
    mechanism's date form fails closed with today, which
    each caller passes explicitly so an identity-less
    record is judged exactly as before. New era rules
    are added with an episode threshold only; no new
    date constants (synthesis §2k, settled form)."""
    if ep_num is not None:
        return ep_num >= from_episode
    if day is None:
        return none
    return day >= _parse_date(from_date)


_SEAL_KEY = None


def _seal_key():
    """The seal HMAC module (v2.11 Batch 17, B17-1e; شورا
    Q1, KEY THE SEAL): loaded lazily through the same
    frozen-tools path pattern as _check_runner, and
    cached. The key itself lives outside the tree (see
    seal_key.py); this loader only finds the code."""
    global _SEAL_KEY
    if _SEAL_KEY is None:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            'seal_key', _frozen_tools_dir() / 'seal_key.py')
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _SEAL_KEY = mod
    return _SEAL_KEY


_ADJUDICATION = None


def _adjudication():
    """The shared adjudication module (v2.12 item 6
    remainder): the release shape rules the apply tool
    (adjudicate_run_record.py) and this seal both
    validate through, loaded lazily through the
    frozen-tools path pattern (as _seal_key) and cached,
    so the two sides cannot drift."""
    global _ADJUDICATION
    if _ADJUDICATION is None:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            'adjudication',
            _frozen_tools_dir() / 'adjudication.py')
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _ADJUDICATION = mod
    return _ADJUDICATION


_DELIVERABLE_SPEC = None


def _deliverable_spec():
    """The shared spec loader module, loaded lazily
    through the frozen-tools path pattern (as
    _seal_key) and cached."""
    global _DELIVERABLE_SPEC
    if _DELIVERABLE_SPEC is None:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            'deliverable_spec',
            _frozen_tools_dir() / 'deliverable_spec.py')
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _DELIVERABLE_SPEC = mod
    return _DELIVERABLE_SPEC


def _in_force_spec_sha256():
    """The SHA-256 of the deliverable spec IN FORCE: the
    shipped src/deliverable-spec.json of this frozen
    format (v2.11 Batch 17, B17-1c). The run record's
    final_gates entry must name exactly this hash — a
    spec edited after the gate ran, or a gate run
    against another spec, does not bind. Batch 17
    Segment C (INV-2): re-pointed to the ONE
    ResolvedSpec — deliverable_spec.resolve_spec reads
    and validates the shipped bytes once; the hash
    returned is that read's. An unreadable or invalid
    in-force spec yields None (no hash can bind)."""
    try:
        _doc, _raw, sha = _deliverable_spec().resolve_spec(
            _frozen_src_dir() / 'deliverable-spec.json')
    except (OSError, ValueError):
        return None
    return sha


# The run record's outcome vocabulary — the format
# contract render_chunks.OUTCOME_VOCABULARY defines; the
# seal validates structure against it without importing
# the recorder.
_RUN_OUTCOME_VOCABULARY = (
    'PASS', 'FAIL', 'ADJUDICATED', 'NOT_APPLICABLE',
    'BLOCKED', 'ERROR', 'INCOMPLETE', 'NOT_RUN',
    # v2.12 item 6 (remainder): the named-FAIL adjudication
    # outcome — spelled exactly as the synthesis names it.
    # A FAIL released by ruling keeps this outcome with
    # its original FAIL preserved on the entry; it is NOT
    # in _RUN_BLOCKING_OUTCOMES because the release itself
    # is validated field by field in
    # _released_outcome_errors — an unvalidated or broken
    # release refuses there, never by vocabulary.
    'released_by_ruling')
_RUN_BLOCKING_OUTCOMES = frozenset({
    'FAIL', 'BLOCKED', 'ERROR', 'INCOMPLETE', 'NOT_RUN'})


def _run_record_errors(run_doc):
    """Structural validation of a machine run record
    (v2.11 Batch 17, B17-1a/b): the record the seal reads
    the final_gates verdict from must be the recorder's
    shape — a gate_outcomes list of entries each naming
    a gate and check_id and carrying an outcome from the
    format vocabulary, and a phases list of named phase
    dicts when present. Anything else is not the
    recorder's output, whatever its signature says (the
    signature attests authorship, never shape)."""
    errors = []
    outcomes = run_doc.get('gate_outcomes')
    if not isinstance(outcomes, list):
        return ['the run record carries no gate_outcomes '
                'list — it is not the recorder\'s shape '
                '(v2.11 Batch 17, B17-1)']
    for i, e in enumerate(outcomes):
        if not isinstance(e, dict) \
                or not isinstance(e.get('gate'), str) \
                or not e.get('gate') \
                or not isinstance(e.get('check_id'), str) \
                or not e.get('check_id') \
                or e.get('outcome') \
                not in _RUN_OUTCOME_VOCABULARY:
            errors.append(
                'run record gate_outcomes[' + str(i) + '] '
                'is not a {gate, check_id, outcome} entry '
                'with an outcome from the format vocabulary '
                '— the record is not the recorder\'s shape '
                '(v2.11 Batch 17, B17-1)')
    phases = run_doc.get('phases')
    if phases is not None:
        if not isinstance(phases, list) or any(
                not isinstance(p, dict)
                or not isinstance(p.get('name'), str)
                for p in phases):
            errors.append(
                'the run record\'s phases are not a list of '
                'named phase records — the record is not '
                'the recorder\'s shape (v2.11 Batch 17, '
                'B17-1)')
    return errors


def _bound_preflight_verdict_errors(record):
    """FAIL verdicts a preflight record declares about
    itself (v2.11 Batch 17, B17-1; Hark seed r3v): a
    layer reporting FAIL, a window-gate section reporting
    pass=false, or a receipt exit_status other than
    'complete'. The seal-side mirror of render_chunks'
    preflight_verdict_problems, applied to the record
    the run record's final_gates entry binds. Lean
    release contract (2026-12-06): a FAIL on validator,
    face_overlap or zoom_framing standing under a
    validated advisory marking (lean_contract.
    excused_layers — the same predicate the render path
    applies) is an advisory finding, not a problem; the
    seal and the render cannot disagree about the same
    record. A BLOCKING-layer FAIL, an unmarked FAIL, or
    a marking whose findings do not cover the record
    still refuses the seal, as do window gates and the
    receipt."""
    problems = []
    excused = _lean_contract().excused_layers(record)
    layers = record.get('layers')
    if isinstance(layers, dict):
        for name, verdict in layers.items():
            if verdict == 'FAIL' and name not in excused:
                problems.append('layer ' + str(name)
                                + ' reports FAIL')
    gates = record.get('window_gates')
    if isinstance(gates, dict):
        for name, section in gates.items():
            if isinstance(section, dict) \
                    and section.get('pass') is False:
                problems.append('window gate ' + str(name)
                                + ' reports pass=false')
    receipt = record.get('receipt')
    if isinstance(receipt, dict):
        status = receipt.get('exit_status')
        if status is not None and status != 'complete':
            problems.append('receipt exit_status is '
                            + repr(status)
                            + ", not 'complete'")
    return problems


def _preflight_self_hash_ok(record):
    """The still_preflight record_sha256 scheme: canonical JSON
    over the record minus its digest field (the _seal encoding)."""
    stored = record.get('record_sha256')
    if not isinstance(stored, str):
        return False
    body = {k: v for k, v in record.items() if k != 'record_sha256'}
    canon = (json.dumps(body, sort_keys=True, ensure_ascii=False,
                        indent=2, allow_nan=False) + '\n').encode()
    return _digest(canon) == stored


def _is_face_era(record):
    """Face-era membership, derived from the record's CONTENT
    (v2.11, Class A1). A record is face-era when its content
    carries the face layer's traces: the receipt binds
    face_overlap.py, or the record binds a 540p manifest, or
    its layers carry a face_overlap verdict, or it carries a
    face_check section. Until this batch the era keyed on the
    record's `version` SELF-STAMP — restamping the record
    (a '2.9' string, or a JSON number 2.10 read back as 2.1)
    moved it across the boundary without touching a single
    verdict the era guards. The stamp is deleted as an input
    (still_preflight no longer writes it); the content is
    what the writer actually did, and it is what the seal
    now reads."""
    if not isinstance(record, dict):
        return False
    receipt = record.get('receipt')
    tools = receipt.get('tools') if isinstance(receipt, dict) \
        else None
    if isinstance(tools, dict) and 'face_overlap.py' in tools:
        return True
    if isinstance(record.get('manifest_540p_sha256'), str):
        return True
    layers = record.get('layers')
    if isinstance(layers, dict) and 'face_overlap' in layers:
        return True
    if isinstance(record.get('face_check'), dict):
        return True
    return False


def _is_receipt_era(record):
    """Era discrimination (v2.7 fix round 1, harvest-7 N1
    residual; v2.11, Class A1: derived from content, not the
    deleted self-stamp). The binding-level path exists for
    genuinely pre-receipt records — everything sealed up to
    E9 carries no receipt and none of the receipt-era content
    below. A record is receipt-era when it carries a receipt,
    or the narration_sha256 field the receipt-era writers
    emit (E9's v2.2 records do not carry the key at all), or
    the full receipt-era layer set (validator..band_fit —
    E9's six-layer set does not cover it), or it is face-era.
    A record carrying receipt-era content WITHOUT its
    receipt had the receipt stripped (or the writer was
    bypassed) and must not be downgraded to stored-verdict
    acceptance by re-sealing its self-hash. A record with no
    receipt-era content stays on the legacy path — such
    records still face every binding-level check."""
    if not isinstance(record, dict):
        return False
    if isinstance(record.get('receipt'), dict):
        return True
    if 'narration_sha256' in record:
        return True
    layers = record.get('layers')
    if isinstance(layers, dict) and set(
            D6_GATE_MANIFEST['receipt_layers']) <= set(layers):
        return True
    return _is_face_era(record)


def _version_tuple(value):
    """A writer version stamp as a (major, minor) tuple,
    or None. Parsed by components — '2.10' as a float is
    2.1, which is exactly the restamp trap Batch 2 closed;
    the tuple keeps 2.10 above 2.9."""
    if isinstance(value, (int, float)) \
            and not isinstance(value, bool):
        value = repr(value)
    if not isinstance(value, str):
        return None
    parts = value.strip().split('.')
    try:
        nums = [int(x) for x in parts[:2]]
    except ValueError:
        return None
    if len(nums) == 1:
        nums.append(0)
    return tuple(nums)


# The v2.2 writer's characteristic shape (measured on
# E9's genuine bound record, preflight-record-fix1.json):
# the full key inventory its writer always emits and its
# exact six-layer set. A pre-receipt claim must carry the
# era's whole shape, not just its stamp.
_V22_CHARACTERISTIC_KEYS = frozenset({
    'adjudications_sha256', 'asr_words_sha256', 'asset_mix',
    'created', 'cues_sha256', 'fps', 'layers',
    'manifest_sha256', 'pack_dir', 'pack_sha256',
    'pool_sha256', 'probes', 'record_sha256',
    'shotlist_sha256', 'stills', 'stills_dir', 'tool',
    'version', 'window_gates'})
_V22_LAYERS = frozenset({
    'geometry', 'layout', 'stills_pack', 'validator',
    'window_gates', 'word_sync'})


def _pre_receipt_evidenced(record):
    """Positive evidence a record was written BEFORE the
    receipt era. Absence of evidence is not evidence —
    the current writer stamps no version and always
    emits receipt-era content, so an era-less record on
    a governed entry proves nothing.

    Batch 16 (Class S, verify-a A2 + Hark re-attack):
    a bare version stamp below 2.7 is a CLAIM the record
    makes about itself, and a 7-key record carrying
    stamp "2.2" (or Hark's "2.6") with its content
    stripped sailed through both era floors on it. A
    stamp is evidence only when the record carries the
    pre-receipt writer's full characteristic shape:
    its complete key inventory, its exact layer set,
    its tool name, and NO receipt-era content (the era
    tests are contradictory otherwise). This is also
    Hark's cross-check in its workable form: on a
    governed entry, a pre-2.7 writer claim must be
    proven by the era's complete shape — E9's genuine
    v2.2 record carries it and stays evidenced; a
    self-written stamp alone never is. (A record
    forged to the FULL shape, self-hash recomputed, is
    the named unkeyed-hash residual, §8 of the batch
    ledger.)"""
    if not isinstance(record, dict):
        return False
    vt = _version_tuple(record.get('version'))
    if vt is None or vt >= (2, 7):
        return False
    if _is_receipt_era(record):
        return False
    if record.get('tool') != 'still_preflight.py':
        return False
    if not _V22_CHARACTERISTIC_KEYS <= set(record):
        return False
    # Batch 17 (B17-11; Hark S-F10): presence is not
    # evidence — the Batch 16 test read the key SET, so
    # a full-shape record whose unread keys (the hashes
    # and fields no seal leg consumes) carried nulls was
    # "evidenced" and sealed. Every characteristic key
    # must carry a value of the era writer's kind,
    # measured on E9's genuine record: hashes are
    # 64-hex strings, created / pack_dir / stills_dir
    # are non-empty strings, fps is a positive number,
    # asset_mix / stills are dicts, probes is a list.
    for key in _V22_CHARACTERISTIC_KEYS:
        value = record.get(key)
        if key.endswith('_sha256'):
            if not isinstance(value, str) or not re.fullmatch(
                    r'[0-9a-f]{64}', value):
                return False
        elif key in ('created', 'pack_dir', 'stills_dir'):
            if not isinstance(value, str) or not value.strip():
                return False
        elif key == 'fps':
            if not isinstance(value, (int, float)) \
                    or isinstance(value, bool) or value <= 0:
                return False
        elif key in ('asset_mix', 'stills'):
            if not isinstance(value, dict):
                return False
        elif key == 'probes':
            if not isinstance(value, list):
                return False
    layers = record.get('layers')
    if not isinstance(layers, dict) \
            or set(layers) != _V22_LAYERS:
        return False
    return True


def _find_packet_file_by_hash(base, want_sha):
    """Locate a packet file by content hash (C-RT04): the seal
    does not trust the record's filenames, only its hashes.
    The search is recursive and extension-free (v2.7 fix
    round 1, harvest-7 N2): the flat *.json glob missed bound
    inputs filed in packet subdirectories — a layout trap,
    since the hash, never the name or place, is the trust.

    Batch 17 (B17-1; Hark S-medium): the walk never follows
    a candidate OUT of the packet — a symlink planted in
    the packet pointing at another episode's file (or any
    outside file) whose bytes hash to the wanted value is
    skipped, on the same containment rule _resolve_triage
    applies to triage references (v2.9, C-F6). A symlink
    resolving INSIDE the packet still counts: containment
    is judged on the resolved path, not on symlinkhood."""
    if base is None or not isinstance(want_sha, str):
        return None
    try:
        root = Path(base).resolve()
        candidates = sorted(p for p in Path(base).rglob('*')
                            if p.is_file())
    except OSError:
        return None
    for p in candidates:
        try:
            if not p.resolve().is_relative_to(root):
                continue
            if _digest(p.read_bytes()) == want_sha:
                return p
        except OSError:
            continue
    return None


def _load_overrides_checked(base):
    """(rows, malformed): an ABSENT overrides.json legitimately
    means no overrides. A PRESENT but unreadable or malformed
    one means the override check could not run (v2.11, Class
    M1, F-14) — the verdict path must hear about it instead of
    silently proceeding with an empty set."""
    if base is None:
        return [], False
    p = Path(base) / 'overrides.json'
    if not p.is_file():
        return [], False
    try:
        data = json.loads(p.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return [], True
    if isinstance(data, dict):
        data = data.get('overrides')
    if not isinstance(data, list):
        return [], True
    return data, False


def _load_overrides(base):
    """The packet's loud overrides (H6): overrides.json beside
    the state record, append-only rows created by the
    episode_state override command. A malformed file yields no
    overrides — a broken excuse is not an excuse."""
    rows, _malformed = _load_overrides_checked(base)
    return rows


def _narration_verdict(preflight, expected_sha):
    """The narration-binding verdict for a bound preflight
    record (v2.11, Class A1, control row A1b / item 11
    seal-side): 'exempt' (pre-receipt era, or the caller could
    not compute the locked narration's digest), 'ok',
    'unbound' (a receipt-era record whose narration_sha256 is
    absent or null — the field its own writer always emits),
    or 'mismatch' (the stamped hash is not the locked
    narration's digest — the samples were gated on a different
    narration than the one that was locked)."""
    if not _is_receipt_era(preflight):
        return 'exempt'
    if expected_sha is None:
        return 'exempt'
    stamped = preflight.get('narration_sha256')
    if not isinstance(stamped, str) or not stamped:
        return 'unbound'
    return 'ok' if stamped == expected_sha else 'mismatch'


def _locked_narration_sha(record, base):
    """The digest of the record's locked narration bytes, or
    None when it cannot be computed here (no text_lock entry,
    or its artifact is unavailable — the artifact's own
    integrity is other checks' business)."""
    if not isinstance(record, dict) or base is None:
        return None
    tl = record.get('stages', {}).get('text_lock')
    if not isinstance(tl, dict):
        return None
    rel = tl.get('artifact')
    if not isinstance(rel, str):
        return None
    try:
        return _digest(_artifact_path(base, rel).read_bytes())
    except (OSError, ValueError):
        return None


def _face_receipt_errors(entry, base, preflight, adjudicated):
    """Whether the depiction receipts on a face-era record
    STAND (v2.11, Class A1, item 3; adjudication-2 item A).

    A receipt stands on the exceptions-register pattern: it
    names its decider, it is scoped (shot + face box), it
    carries an expiry, and the decision record is bound by
    hash. The preflight record's face_adjudications_sha256
    must name a file in the packet; every adjudicated entry
    in the record must trace to a row of that file (shot +
    box, via face_overlap's own matcher); the row must name
    a decider (`by`) and an `expires` date unexpired on the
    entry's applicability date; and the record's own copy of
    the receipt must carry the same decider and expiry — a
    record may not quietly re-date or re-attribute a receipt.
    Any failure is a FAIL: an unsigned or unbound override
    does not stand."""
    P = "stage 'scene_sample' D6"
    want = preflight.get('face_adjudications_sha256')
    if not isinstance(want, str) or not want:
        return [P + ': the preflight face_check carries '
                'adjudicated depiction(s) but the record binds '
                'no face_adjudications_sha256 — an unbound '
                'override does not stand (v2.11, Class A1, '
                'item 3)']
    path = _find_packet_file_by_hash(base, want)
    if path is None:
        return [P + ': the adjudications file bound by '
                'face_adjudications_sha256 ('
                + want[:12] + '…) is not in the packet — an '
                'unbound override does not stand (v2.11, '
                'Class A1, item 3)']
    try:
        rows = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return [P + ': the bound adjudications file at '
                + str(path) + ' cannot be read — the receipts '
                'cannot be verified (v2.11, Class A1, item 3)']
    if isinstance(rows, dict):
        rows = rows.get('adjudications')
    if not isinstance(rows, list):
        return [P + ': the bound adjudications file at '
                + str(path) + ' is not a list of rows — the '
                'receipts cannot be verified (v2.11, Class '
                'A1, item 3)']
    sys.path.insert(0, str(_frozen_tools_dir()))
    import face_overlap as _fo
    app_date = _applicability_date(entry) \
        if isinstance(entry, dict) else _today()
    errors = []
    for adj in adjudicated:
        label = (P + ': adjudicated depiction on shot '
                 + str(adj.get('shot_id')
                       if isinstance(adj, dict) else '?'))
        if not isinstance(adj, dict) \
                or not isinstance(adj.get('face'), dict):
            errors.append(label + ' carries no face box — '
                          'an unscoped receipt does not stand '
                          '(v2.11, Class A1, item 3)')
            continue
        row = _fo.adjudication_for(rows, adj.get('shot_id'),
                                   adj['face'])
        if row is None:
            errors.append(label + ' traces to no depiction '
                          'row in the bound adjudications '
                          'file — an unbound override does '
                          'not stand (v2.11, Class A1, item 3)')
            continue
        by = row.get('by')
        if not isinstance(by, str) or not by.strip():
            errors.append(label + ': the adjudication row '
                          'names no decider (`by`) — an '
                          'unsigned override does not stand '
                          '(v2.11, Class A1, item 3)')
        elif adj.get('by') != by:
            errors.append(label + ": the record's copy of "
                          'the receipt names decider '
                          + repr(adj.get('by')) + ' but the '
                          'bound row names ' + repr(by)
                          + ' (v2.11, Class A1, item 3)')
        expires = _parse_date(row.get('expires'))
        if expires is None:
            errors.append(label + ': the adjudication row '
                          'carries no parseable `expires` — '
                          'a receipt without an expiry does '
                          'not stand (v2.11, Class A1, item 3)')
        elif app_date is not None and expires < app_date:
            errors.append(label + ': the adjudication row '
                          'expired ' + str(row.get('expires'))
                          + ', before this entry\'s '
                          'applicability date '
                          + app_date.isoformat() + ' — an '
                          'expired receipt does not stand '
                          '(v2.11, Class A1, item 3)')
        if adj.get('expires') != row.get('expires'):
            errors.append(label + ": the record's copy of "
                          'the receipt carries expiry '
                          + repr(adj.get('expires')) + ' but '
                          'the bound row carries '
                          + repr(row.get('expires'))
                          + ' (v2.11, Class A1, item 3)')
    return errors


def _bound_face_rows(base, preflight):
    """The adjudication rows bound by the preflight record's
    face_adjudications_sha256: (rows, None) or (None, error).
    The seal does not trust the record's filenames, only its
    hashes (the _face_receipt_errors pattern, shared by the
    Class B verifiers below)."""
    P = "stage 'scene_sample' D6"
    want = preflight.get('face_adjudications_sha256')
    if not isinstance(want, str) or not want:
        return None, (P + ': the record binds no '
                      'face_adjudications_sha256 — an unbound '
                      'override does not stand (v2.11, Class '
                      'A1, item 3)')
    path = _find_packet_file_by_hash(base, want)
    if path is None:
        return None, (P + ': the adjudications file bound '
                      'by face_adjudications_sha256 ('
                      + want[:12] + '…) is not in the packet '
                      '— an unbound override does not stand '
                      '(v2.11, Class A1, item 3)')
    try:
        rows = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None, (P + ': the bound adjudications file '
                      'at ' + str(path) + ' cannot be read')
    if isinstance(rows, dict):
        rows = rows.get('adjudications')
    if not isinstance(rows, list):
        return None, (P + ': the bound adjudications file '
                      'at ' + str(path) + ' is not a list of '
                      'rows')
    return rows, None


def _receipt_standing_errors(P, label, row, adj, app_date):
    """The exceptions-register standing checks shared by
    every face receipt kind (Class A1's pattern): the row
    names a decider and an unexpired expiry, and the
    record's copy carries the same decider and expiry — a
    record may not quietly re-date or re-attribute a
    receipt."""
    errors = []
    by = row.get('by')
    if not isinstance(by, str) or not by.strip():
        errors.append(label + ': the adjudication row '
                      'names no decider (`by`) — an unsigned '
                      'override does not stand (v2.11, Class '
                      'A1, item 3)')
    elif adj.get('by') != by:
        errors.append(label + ": the record's copy of the "
                      'receipt names decider '
                      + repr(adj.get('by')) + ' but the '
                      'bound row names ' + repr(by)
                      + ' (v2.11, Class A1, item 3)')
    expires = _parse_date(row.get('expires'))
    if expires is None:
        errors.append(label + ': the adjudication row '
                      'carries no parseable `expires` — a '
                      'receipt without an expiry does not '
                      'stand (v2.11, Class A1, item 3)')
    elif app_date is not None and expires < app_date:
        errors.append(label + ': the adjudication row '
                      'expired ' + str(row.get('expires'))
                      + ', before this entry\'s applicability '
                      'date ' + app_date.isoformat() + ' — an '
                      'expired receipt does not stand '
                      '(v2.11, Class A1, item 3)')
    if adj.get('expires') != row.get('expires'):
        errors.append(label + ": the record's copy of the "
                      'receipt carries expiry '
                      + repr(adj.get('expires')) + ' but the '
                      'bound row carries '
                      + repr(row.get('expires'))
                      + ' (v2.11, Class A1, item 3)')
    return errors


def _face_item9_errors(entry, base, preflight, entries,
                       box_key='face'):
    """Whether the item-9 (false-face) adjudications on a
    Class B record STAND (v2.11, Class B, item 9).

    A false-face row excuses a claimed face (a poster, a
    statue, a pattern — the E10_24 phantom shape) only with
    the gate's OWN re-detection proof at the gate-FIXED
    parameters plus a viewed-crop receipt: the row's
    redetection must name face_overlap's
    REDETECTION_PARAMS_ID (author-chosen parameters never
    stand), its outcome must be recorded and match the
    record's copy, the viewed crop must be a file in the
    packet named by hash, and the receipt must stand on the
    exceptions-register pattern (decider, expiry).

    The F-1b cross-check shape (box_key='event') is the
    same discipline on the second binding: the entry
    carries an `event` box (frame space) instead of a raw
    `face` box, and traces to a bound false_face row
    naming that event — the row whose gate-fixed
    re-detection ran over the event's raw preimage region
    on its registered carrier, with a viewed crop OF THE
    STILL as its receipt. One verification path serves
    both shapes (M2): params_id equality, recorded-outcome
    equality, crop-in-packet, receipt standing."""
    P = "stage 'scene_sample' D6"
    shape = 'item-9' if box_key == 'face' \
        else 'item-9 cross-check'
    cite = 'item 9' if box_key == 'face' \
        else 'item 9 / F-1b'
    rows, err = _bound_face_rows(base, preflight)
    if err is not None:
        return [err.replace('an unbound override',
                            'an unbound ' + shape
                            + ' adjudication')]
    sys.path.insert(0, str(_frozen_tools_dir()))
    import face_overlap as _fo
    app_date = _applicability_date(entry) \
        if isinstance(entry, dict) else _today()
    errors = []
    for adj in entries:
        label = (P + ': face ' + shape + ' adjudication on '
                 'shot '
                 + str(adj.get('shot_id')
                       if isinstance(adj, dict) else '?'))
        if not isinstance(adj, dict) \
                or not isinstance(adj.get(box_key), dict):
            errors.append(label + ' carries no ' + box_key
                          + ' box — an unscoped receipt does '
                          'not stand (v2.11, Class B, '
                          + cite + ')')
            continue
        row = None
        for cand in rows:
            if not isinstance(cand, dict) \
                    or cand.get('kind') != 'false_face' \
                    or cand.get('shot_id') != adj.get('shot_id'):
                continue
            box = cand.get(box_key)
            if not (isinstance(box, (list, tuple))
                    and len(box) == 4):
                continue
            want = {'x': float(box[0]), 'y': float(box[1]),
                    'w': float(box[2]), 'h': float(box[3])}
            if _fo._iou(adj[box_key], want) \
                    >= _fo.ADJUDICATION_IOU:
                row = cand
                break
        if row is None:
            errors.append(label + ' traces to no false_face '
                          + ('row' if box_key == 'face'
                             else 'row naming this event')
                          + ' in the bound adjudications '
                          'file — an unbound override does '
                          'not stand (v2.11, Class B, '
                          + cite + ')')
            continue
        proof = row.get('redetection')
        if not isinstance(proof, dict) \
                or proof.get('params_id') \
                != _fo.REDETECTION_PARAMS_ID:
            errors.append(label + ': the adjudication '
                          'row carries no re-detection proof '
                          'at the gate-fixed parameters ('
                          + _fo.REDETECTION_PARAMS_ID + ') — '
                          'author-chosen parameters never '
                          'stand (v2.11, Class B, ' + cite
                          + ')')
        elif not isinstance(proof.get('outcome'), str) \
                or not proof.get('outcome'):
            errors.append(label + ': the re-detection '
                          'proof records no outcome (v2.11, '
                          'Class B, ' + cite + ')')
        elif adj.get('redetection') != proof:
            errors.append(label + ": the record's copy of "
                          'the re-detection proof does not '
                          'match the bound row — a record may '
                          'not re-attribute a proof (v2.11, '
                          'Class B, ' + cite + ')')
        crop_sha = row.get('viewed_crop_sha256')
        if not isinstance(crop_sha, str) or not crop_sha:
            errors.append(label + ': the adjudication row '
                          'carries no viewed-crop receipt '
                          '(v2.11, Class B, ' + cite + ')')
        elif adj.get('viewed_crop_sha256') != crop_sha:
            errors.append(label + ": the record's copy of "
                          'the viewed-crop receipt does not '
                          'match the bound row (v2.11, Class '
                          'B, ' + cite + ')')
        elif _find_packet_file_by_hash(base, crop_sha) is None:
            errors.append(label + ': the viewed crop bound '
                          'by viewed_crop_sha256 ('
                          + crop_sha[:12] + '…) is not in the '
                          'packet — the receipt cannot be '
                          'verified (v2.11, Class B, ' + cite
                          + ')')
        errors.extend(_receipt_standing_errors(
            P, label, row, adj, app_date))
    return errors


def _face_manual_errors(entry, base, preflight, fc):
    """Manual face additions recorded on a Class B record
    must trace to manual_face rows in the bound
    adjudications file (shot + raw box): detector silence
    is data, but an addition is a receipt — an untraceable
    addition does not stand."""
    P = "stage 'scene_sample' D6"
    manual = []
    for shot in fc.get('shots') or []:
        if not isinstance(shot, dict):
            continue
        for face in shot.get('faces') or []:
            if isinstance(face, dict) \
                    and face.get('source') == 'manual':
                manual.append((shot.get('shot_id'),
                               face.get('raw') or {}))
    if not manual:
        return []
    rows, err = _bound_face_rows(base, preflight)
    if err is not None:
        return [P + ': the preflight face_check records '
                + str(len(manual)) + ' manual face '
                'addition(s) but ' + err.split(': ', 1)[-1]]
    errors = []
    for sid, raw in manual:
        found = False
        for row in rows:
            if not isinstance(row, dict) \
                    or row.get('kind') != 'manual_face' \
                    or row.get('shot_id') != sid:
                continue
            box = row.get('face')
            if not (isinstance(box, (list, tuple))
                    and len(box) == 4):
                continue
            if all(abs(float(box[i]) - float(raw.get(k, -1)))
                   <= 1.0
                   for i, k in enumerate(('x', 'y', 'w', 'h'))):
                found = True
                break
        if not found:
            errors.append(
                P + ': a manual face addition on shot '
                + str(sid) + ' traces to no manual_face row '
                'in the bound adjudications file — an '
                'unrecorded addition does not stand '
                '(v2.11, Class B)')
    return errors


def _face_content_errors(entry, base, preflight,
                         advisory_face=False):
    """The face verdict DERIVED from face_check content
    (v2.11, Class A1, item 3). Until this batch the seal read
    only the stored layers.face_overlap verdict for the face
    layer, so a record could carry a photographic-face
    violation in face_check.violations under a PASS layer
    and seal (the PASS-with-recorded-violation shape). The
    derivation: recorded violations FAIL, whatever the layer
    claims; adjudicated depictions stand only as receipts
    (_face_receipt_errors). On a Class B record (tool
    face_overlap/2.11) the derivation extends: a shot state
    recorded INCOMPLETE refuses (a cannot-run face state
    never seals as PASS), item-9 adjudications verify
    against the gate-fixed re-detection proof + viewed-crop
    receipt (_face_item9_errors), and manual face additions
    must trace to bound rows (_face_manual_errors).
    Item-9 entries carrying an `event` box are the F-1b
    cross-check shape and verify through the same path on
    that binding (box_key='event').

    Lean release contract (2026-12-06): with
    `advisory_face` set — the caller has validated the
    record's advisory marking for face_overlap and its
    findings against this very content
    (_face_advisory_covers) — the two FINDING legs (the
    recorded violations, the INCOMPLETE shot states) are
    advisory findings and produce no errors here. The
    adjudication-receipt legs below are proof machinery,
    not findings, and stay strict under any marking."""
    fc = preflight.get('face_check')
    if not isinstance(fc, dict):
        return []  # a missing section is the era block's BLOCKED
    P = "stage 'scene_sample' D6"
    errors = []
    violations = fc.get('violations')
    if isinstance(violations, list) and violations \
            and not advisory_face:
        errors.append(
            P + ': the preflight face_check records '
            + str(len(violations)) + ' unadjudicated face '
            'violation(s) — the face verdict is derived from '
            'the face_check content at seal time, and a '
            'recorded violation fails the seal whatever the '
            'stored layer verdict claims (v2.11, Class A1, '
            'item 3)')
    adjudicated = fc.get('adjudicated')
    if not isinstance(adjudicated, list):
        adjudicated = []
    if fc.get('tool') == 'face_overlap/2.11':
        for shot in fc.get('shots') or []:
            if isinstance(shot, dict) \
                    and shot.get('state') == 'INCOMPLETE' \
                    and not advisory_face:
                errors.append(
                    P + ': the preflight face_check records '
                    'shot ' + str(shot.get('shot_id'))
                    + ' INCOMPLETE ('
                    + ', '.join(
                        str(r.get('reason'))
                        for r in shot.get(
                            'incomplete_reasons') or [])
                    + ') — an incomplete face state refuses '
                    'the seal (v2.11, Class B; M1 status '
                    'model)')
        depiction = [a for a in adjudicated
                     if not isinstance(a, dict)
                     or a.get('kind') in (None, 'depiction')]
        if depiction:
            errors.extend(_face_receipt_errors(
                entry, base, preflight, depiction))
        item9 = [a for a in adjudicated
                 if isinstance(a, dict)
                 and a.get('kind') == 'false_face'
                 and not isinstance(a.get('event'), dict)]
        if item9:
            errors.extend(_face_item9_errors(
                entry, base, preflight, item9))
        cross = [a for a in adjudicated
                 if isinstance(a, dict)
                 and a.get('kind') == 'false_face'
                 and isinstance(a.get('event'), dict)]
        if cross:
            errors.extend(_face_item9_errors(
                entry, base, preflight, cross,
                box_key='event'))
        errors.extend(_face_manual_errors(
            entry, base, preflight, fc))
    elif adjudicated:
        errors.extend(_face_receipt_errors(
            entry, base, preflight, adjudicated))
    return errors


def _derived_face_status(preflight, base, entry=None):
    """The seal's derived face status for a preflight record:
    'PASS', 'ADJUDICATED' (violations excused by standing
    depiction receipts — a visible non-PASS status, never a
    plain PASS), 'FAIL', or None when the record is not
    face-era or carries no face_check to derive from. This
    is the status value the brief's depiction fixture
    asserts on; _seal_diff stores it on the entry."""
    if not _is_face_era(preflight):
        return None
    fc = preflight.get('face_check')
    if not isinstance(fc, dict):
        return None
    if _face_content_errors(entry, base, preflight):
        return 'FAIL'
    adjudicated = fc.get('adjudicated')
    if isinstance(adjudicated, list) and adjudicated:
        return 'ADJUDICATED'
    return 'PASS'


ROOTFIX_LAYER_TOOLS = (('zoom_framing', 'zoom_framing_check.py'),
                       ('endcard', 'endcard_check.py'))


def _d6_rootfix_errors(preflight, recorded_tools, tools_dir):
    """2026-12-04 root fix (H9 pattern): present-only
    enforcement of the zoom-framing and EndCard bindings.
    The writer stamps each layer verdict and its gate
    module's tool hash together, always; a record carrying
    exactly one of a pair was stripped of the other —
    deleting the layer verdict (or the tool key) to make a
    later gate edit invisible is refused here (the B17-2
    pair-agreement rule, applied to the new gates). Both
    absent is the pre-fix shape (every record sealed before
    this fix, E14's included) and stays tolerated; both
    present are value-checked: the layer verdict must read
    PASS and the recorded tool hash must equal the gate
    file on disk NOW. Returns (blocked, fails)."""
    blocked, fails = [], []
    P = "stage 'scene_sample' D6"
    layers = preflight.get('layers')
    layers = layers if isinstance(layers, dict) else {}
    for layer_name, tool_name in ROOTFIX_LAYER_TOOLS:
        has_layer = layer_name in layers
        has_tool = tool_name in recorded_tools
        if has_layer != has_tool:
            blocked.append(('rootfix_stale_tool', P + ' is BLOCKED: '
                            'the preflight record carries '
                            'only one of the root-fix binding '
                            'pair (' + layer_name + ' layer '
                            'verdict, the ' + tool_name
                            + ' tool hash) — the writer stamps '
                            'both together, so one was stripped '
                            'after the run; re-run the '
                            'preflight (2026-12-04 root fix)'))
            continue
        if not has_layer:
            continue
        if str(layers[layer_name]).upper() != 'PASS':
            # Lean release contract (2026-12-06): a
            # zoom_framing verdict standing under a
            # validated advisory marking whose findings
            # cover the record's own zoom section is an
            # advisory finding, not a seal failure. The
            # EndCard verdict is never excused this way.
            marking = _advisory_marking(preflight, layer_name) \
                if layer_name == 'zoom_framing' else None
            if marking is None or not _zoom_advisory_covers(
                    preflight, marking):
                fails.append(P + ': the preflight layer '
                             + layer_name + ' reports '
                             + str(layers[layer_name]) + ', not '
                             'PASS — layer verdicts are read at '
                             'seal time (2026-12-04 root fix)')
        tool_p = tools_dir / tool_name
        tool_now = (_digest(tool_p.read_bytes())
                    if tool_p.is_file() else None)
        if recorded_tools.get(tool_name) != tool_now:
            blocked.append(('rootfix_stale_tool', P + ' is BLOCKED: '
                            'gate code changed since the '
                            'preflight ran (' + tool_name
                            + ') — the receipt is stale; '
                            're-run the preflight '
                            '(2026-12-04 root fix)'))
    return blocked, fails


CATALOGUE_ENV = 'EPISODE_STATE_SERIES_CATALOGUE'


def _canonical_catalogue_path():
    """The series catalogue the seal trusts:
    docs/series-catalogue.json at the repository root
    (this file lives at TOOLCHAIN/SYSTEM/scripts/
    python/). Fixture catalogues are honoured only with
    the test sentinel set (same pattern as the register),
    so unit fixtures never inherit the real production
    marking (audit fix 2026-12-10)."""
    override = os.environ.get(CATALOGUE_ENV)
    if override and os.environ.get(TEST_SENTINEL_ENV):
        return Path(override)
    return Path(__file__).resolve().parents[4] / 'docs' / \
        'series-catalogue.json'


def _d6_rootfix_era_errors(entry, preflight, recorded_tools,
                           tools_dir, catalogue_path=None,
                           ep_num=None):
    """Gate repair E6/E3 (2026-12-04): the MANDATORY form
    of the root-fix bindings for scene_sample entries
    whose applicability date is on/after
    ROOTFIX_BINDING_FROM. _d6_rootfix_errors above is
    present-only, so a record with BOTH layer verdicts
    and BOTH receipt-tool hashes stripped passed the
    seal untouched — neither gate was ever mandatory at
    seal time. For post-effective entries both halves
    are required present: the layer verdicts (present,
    and PASS — a recorded FAIL still fails), the
    receipt-tool hashes (present, and equal to the files
    on disk NOW), and the endcard section's
    catalogue_sha256, equal to the canonical catalogue's
    hash (E3: a stale or substituted catalogue read at
    preflight time cannot stand in for the record).
    Pre-effective entries return nothing here — the
    present-only behaviour stands for them and nothing
    retro-blocks a sealed record. An entry whose date
    cannot be parsed is treated as post-effective (fail
    closed). Returns (blocked, fails).

    Programme item (k): from ROOTFIX_BINDING_FROM_EPISODE
    the episode key decides whenever the record carries
    an episode identity (`ep_num`, threaded from the
    record's slug through _d6_trust_errors)."""
    entry_date = _applicability_date(entry)
    if not _era_reached(entry_date, ROOTFIX_BINDING_FROM,
                        ep_num, ROOTFIX_BINDING_FROM_EPISODE,
                        none=True):
        return [], []
    blocked, fails = [], []
    P = "stage 'scene_sample' D6"
    layers = preflight.get('layers')
    layers = layers if isinstance(layers, dict) else {}
    for layer_name, tool_name in ROOTFIX_LAYER_TOOLS:
        if layer_name not in layers:
            blocked.append(
                ('rootfix_binding', P + ' is BLOCKED: the '
                 'preflight record carries no ' + layer_name
                 + ' layer verdict — for scene_sample '
                 'entries of episode '
                 + str(ROOTFIX_BINDING_FROM_EPISODE)
                 + '+ (dated on/after '
                 + ROOTFIX_BINDING_FROM + ' in a record '
                 'carrying no episode identity) the '
                 'zoom-framing / EndCard bindings are '
                 'mandatory, not present-only (gate repair '
                 'E6); re-run the preflight with the '
                 'current toolchain'))
        elif str(layers[layer_name]).upper() != 'PASS':
            # Lean release contract (2026-12-06): as in
            # _d6_rootfix_errors — a zoom_framing verdict
            # under a validated, content-covering advisory
            # marking is an advisory finding. A MISSING
            # verdict stays BLOCKED above: absence is
            # never an advisory pass.
            marking = _advisory_marking(preflight, layer_name) \
                if layer_name == 'zoom_framing' else None
            if marking is None or not _zoom_advisory_covers(
                    preflight, marking):
                fails.append(P + ': the preflight layer '
                             + layer_name + ' reports '
                             + str(layers[layer_name]) + ', not '
                             'PASS — layer verdicts are read at '
                             'seal time (2026-12-04 root fix)')
        tool_p = tools_dir / tool_name
        tool_now = (_digest(tool_p.read_bytes())
                    if tool_p.is_file() else None)
        if tool_name not in recorded_tools:
            blocked.append(
                ('rootfix_binding', P + ' is BLOCKED: the '
                 'preflight receipt does not bind '
                 + tool_name + ' — for scene_sample entries '
                 'of episode '
                 + str(ROOTFIX_BINDING_FROM_EPISODE)
                 + '+ (dated on/after '
                 + ROOTFIX_BINDING_FROM + ' in a record '
                 'carrying no episode identity) the binding '
                 'is mandatory (gate repair E6); re-run '
                 'the preflight with the current '
                 'toolchain'))
        elif recorded_tools.get(tool_name) != tool_now:
            blocked.append(('rootfix_stale_tool', P + ' is BLOCKED: '
                            'gate code changed since the '
                            'preflight ran (' + tool_name
                            + ') — the receipt is stale; '
                            're-run the preflight '
                            '(gate repair E6)'))
    # Round 4 (fourth re-attack, V1): the layer verdict
    # must agree with the record's OWN sections. The
    # writer stamps layers.<name> FROM the section it
    # ships in the same record (still_preflight writes
    # layers.zoom_framing from the zoom layer's status,
    # layers.endcard from the endcard layer's), and each
    # section's status is itself derived from its cards
    # / shots. A record whose layers claim PASS over
    # sections that say otherwise — the forged-PASS
    # shape, self-hash recomputed — is refused here, on
    # the record's own content, exactly as the face
    # verdict is re-derived from the face_check content
    # (Class A1, item 3). What this does NOT do is
    # re-run the gates: a record fabricated consistently
    # throughout remains the attestation class the trust
    # model already records (the seal-key holder is the
    # owner's own agent; git history is the transparency
    # log) — see DECISIONS, round 4.
    for layer_name, section_key in (
            ('zoom_framing', 'zoom_framing'),
            ('endcard', 'endcard')):
        section = preflight.get(section_key)
        if not isinstance(section, dict):
            # Round 8 (re-attack 3, NV-8): no section at
            # all under a stamped layer verdict — the
            # same absence shape as the hash-only section
            # below, and the same refusal.
            if layer_name in layers:
                fails.append(P + ': the preflight layer '
                             + layer_name + ' reports '
                             + str(layers[layer_name])
                             + ' but the record carries '
                             'no ' + section_key
                             + ' section at all — a layer '
                             'verdict with nothing to '
                             'agree with is not a verdict '
                             '(round 8, NV-8: absence is '
                             'never a pass)')
            continue
        sec_status = section.get('status')
        items_key = 'cards' if section_key == 'endcard' \
            else 'shots'
        items = section.get(items_key)
        # Round 6 (re-attack A class 5): the round-4
        # agreement checks engaged only on the writer's
        # exact shapes — a string status AND a non-empty
        # items list whose states use the exact verdict
        # vocabulary. Six executed variants passed with
        # a layer PASS stamped over a failing section:
        # the status key deleted, the status a list, a
        # card whose state reads PASS while its
        # violations list keeps the failure, the items
        # renamed to another key, an empty cards list
        # beside untitled_endcards: 1, and a card state
        # of 'FAILED'. The checks now engage whenever
        # the section PRESENTS verdict content (a status
        # key, the items key, or — endcard —
        # untitled_endcards), and the derivation reads
        # what the writer records: a non-empty
        # violations list is a failure whatever the
        # state claims, and a state outside the passing
        # vocabulary {PASS, OUT_OF_SCOPE, INCOMPLETE}
        # derives FAIL, never PASS. A section presenting
        # NO verdict content (the era fixture's
        # hash-only endcard section) keeps the round-4
        # behaviour — the binding above judges it.
        #
        # Round 8 (re-attack 3, NV-8) SUPERSESSION: the
        # hash-only carve-out above is closed. An
        # era-bound record whose endcard section was
        # reduced to {catalogue_sha256} — status and
        # cards deleted, the hash kept — sealed clean
        # with layers.endcard = PASS stamped over
        # nothing: every agreement check skipped a
        # section presenting no content, and the
        # catalogue-hash check below read the kept hash
        # and passed. In this era the layer verdicts are
        # MANDATORY (the binding above), so a stamped
        # verdict whose section presents no verdict
        # content agrees with nothing — absence is never
        # a pass, and the seal fails. (Real sealed
        # records are untouched: pre-era records return
        # before this loop, and every real preflight
        # writer records full sections.)
        presents = isinstance(section, dict) and (
            'status' in section or items_key in section
            or (section_key == 'endcard'
                and 'untitled_endcards' in section))
        if not presents and layer_name in layers:
            fails.append(P + ': the preflight layer '
                         + layer_name + ' reports '
                         + str(layers[layer_name])
                         + ' but the record\'s own '
                         + section_key + ' section '
                         'presents no verdict content '
                         '(no status, no ' + items_key
                         + ') — a layer verdict with '
                         'nothing to agree with is not a '
                         'verdict (round 8, NV-8: absence '
                         'is never a pass)')
        if presents and not isinstance(sec_status, str):
            fails.append(P + ': the preflight '
                         + section_key
                         + ' section presents verdict '
                         'content but no readable status '
                         '— the section does not agree '
                         'with itself (round 6, V1 '
                         'shapes)')
            sec_status = None
        if presents and not isinstance(items, list):
            fails.append(P + ': the preflight '
                         + section_key
                         + ' section presents verdict '
                         'content but no ' + items_key
                         + ' list — the section does not '
                         'agree with itself (round 6, V1 '
                         'shapes)')
            items = None
        if layer_name in layers \
                and isinstance(sec_status, str) \
                and str(layers[layer_name]).upper() \
                != sec_status.upper():
            fails.append(P + ': the preflight layer '
                         + layer_name + ' reports '
                         + str(layers[layer_name])
                         + ' but the record\'s own '
                         + section_key + ' section reports '
                         + sec_status + ' — the layer '
                         'verdict does not agree with the '
                         'section it was stamped from '
                         '(round 4, V1)')
        untitled = section.get('untitled_endcards') \
            if isinstance(section, dict) \
            and section_key == 'endcard' else None
        untitled_pos = isinstance(untitled, int) \
            and not isinstance(untitled, bool) \
            and untitled > 0
        if presents and isinstance(items, list) \
                and isinstance(sec_status, str) \
                and (items or untitled_pos):
            item_states = []
            item_fail = False
            for it in items:
                if not isinstance(it, dict):
                    item_fail = True
                    continue
                st = str(it.get('state')).upper()
                item_states.append(st)
                if it.get('violations'):
                    item_fail = True
                elif st not in ('PASS', 'OUT_OF_SCOPE',
                                'INCOMPLETE'):
                    item_fail = True
            derived = 'FAIL' if item_fail \
                or 'FAIL' in item_states else \
                'INCOMPLETE' if 'INCOMPLETE' in item_states \
                or untitled_pos \
                else 'PASS'
            if sec_status.upper() != derived:
                fails.append(P + ': the preflight '
                             + section_key
                             + ' section reports '
                             + sec_status
                             + ' but its own cards/shots '
                             'derive ' + derived
                             + ' — the section does not '
                             'agree with its content '
                             '(round 4, V1; round 6 '
                             'shapes)')
    endcard_sec = preflight.get('endcard')
    recorded_cat = (endcard_sec.get('catalogue_sha256')
                    if isinstance(endcard_sec, dict)
                    else None)
    if not isinstance(recorded_cat, str) or not recorded_cat:
        blocked.append(
            ('rootfix_binding', P + ' is BLOCKED: the '
             'preflight record\'s endcard section carries '
             'no catalogue_sha256 — for scene_sample '
             'entries dated on/after '
             + ROOTFIX_BINDING_FROM + ' the catalogue '
             'binding is mandatory (gate repair E3); '
             're-run the preflight with the current '
             'toolchain'))
    else:
        canonical = (Path(catalogue_path)
                     if catalogue_path is not None
                     else _canonical_catalogue_path())
        cat_now = (_digest(canonical.read_bytes())
                   if canonical.is_file() else None)
        if cat_now is None:
            blocked.append(
                ('stale_catalogue', P + ' is BLOCKED: the '
                 'canonical series catalogue is not '
                 'readable at ' + str(canonical) + ' — the '
                 'EndCard catalogue binding cannot be '
                 'verified (gate repair E3)'))
        elif recorded_cat != cat_now:
            blocked.append(
                ('stale_catalogue', P + ' is BLOCKED: the '
                 'preflight read a series catalogue whose '
                 'SHA-256 does not match the canonical '
                 'catalogue (' + str(canonical) + ') — a '
                 'stale or substituted catalogue cannot '
                 'stand in for the record (gate repair E3); '
                 're-run the preflight against the '
                 'canonical catalogue'))
    return blocked, fails


def _d6_trust_errors(entry, base, preflight,
                     narration_sha256=None, record_path=None,
                     episode=None, already_sealed=False):
    """C-RT04 + Group H checks over a resolved preflight record.

    Returns (blocked, fails, overridden_notes): missing or
    unverifiable evidence is BLOCKED; evidence that is present
    but wrong is a FAIL. A loud override bound to this record's
    file hash excuses BLOCKED items only — it can never flip a
    FAIL (شورا hard limit: an override cannot manufacture
    execution proof or turn a failed mandatory check into a
    pass). Records written before the receipt era (no receipt,
    writer version below 2.7 — see _is_receipt_era) verify at
    the binding level: input hashes present and found in the
    packet, self-hash intact, gate sections complete. A
    receipt-era record WITHOUT a receipt is BLOCKED, not
    downgraded: its own version stamp proves the writer
    emitted one, so its absence means the receipt was
    stripped (harvest-7 N1 residual). Current records with a
    receipt additionally verify it (tool + config hashes
    against the files on disk NOW, git tree clean) and
    RE-DERIVE the window gates from the bound shotlist +
    manifest: the stored verdicts are not evidence.
    """
    # v2.9 (item 10): BLOCKED items carry a REASON KEY. A loud
    # override excuses only the keys its row names in
    # "excuses" — v2.7's wholesale `blocked = []` let one
    # override for a missing input also excuse a dirty tree
    # and a stale receipt (audit-3 #4 / audit-4 F7), and a
    # BLOCKED record skipped re-derivation entirely, so the
    # would-be FAIL was never computed.
    blocked, fails = [], []
    # Advisory notes (lean release contract, 2026-12-06)
    # collect from the top: the layer legs below append
    # them, and the override section further down appends
    # to the same list.
    notes = []
    P = "stage 'scene_sample' D6"
    sl_sha = preflight.get('shotlist_sha256')
    mf_sha = preflight.get('manifest_sha256')
    if not isinstance(sl_sha, str) or not isinstance(mf_sha, str):
        blocked.append(('inputs', P + ' is BLOCKED: the bound '
                        'preflight record declares no '
                        'shotlist_sha256 / manifest_sha256 — its '
                        'verdicts cannot be tied to any inputs '
                        '(v2.7 trust model, C-RT04)'))
        sl_file = mf_file = None
    else:
        sl_file = _find_packet_file_by_hash(base, sl_sha)
        mf_file = _find_packet_file_by_hash(base, mf_sha)
        if sl_file is None or mf_file is None:
            blocked.append(('inputs', P + ' is BLOCKED: the '
                            "preflight record's declared inputs "
                            '(shotlist ' + str(sl_sha)[:12]
                            + '…, manifest ' + str(mf_sha)[:12]
                            + '…) are not in the packet — the '
                            'record is untied to this episode '
                            '(v2.7 trust model, C-RT04)'))
    if not _preflight_self_hash_ok(preflight):
        fails.append(P + ': the bound preflight record_sha256 '
                     'does not verify — the record was edited '
                     'after it was written (v2.7 trust model)')
    gates = preflight.get('window_gates')
    if isinstance(gates, dict):
        for gate in D6_GATE_MANIFEST['required_window_gates']:
            if not isinstance(gates.get(gate), dict):
                blocked.append(('gate_sections',
                                P + ' is BLOCKED: the bound '
                                'preflight record carries no '
                                'window_gates.' + gate + ' section '
                                '— the required-gate manifest is '
                                'incomplete (v2.7 trust model, H2)'))
    receipt = preflight.get('receipt')
    if not isinstance(receipt, dict) and _is_receipt_era(preflight):
        blocked.append(('receipt_stripped',
                        P + ' is BLOCKED: the bound preflight '
                        'record carries receipt-era content '
                        '(the receipt-era layer set, a '
                        'narration_sha256 field, or face-era '
                        'bindings — the signals _is_receipt_era '
                        'derives the era from) but no receipt: '
                        'the receipt was stripped or the writer '
                        'was bypassed. Binding-level '
                        'verification is reserved for genuinely '
                        'pre-receipt records (v2.7 fix round 1, '
                        'harvest-7 N1; v2.11, Class A1: era from '
                        'content, not the deleted version '
                        'self-stamp)'))
    # v2.9 (item 11; audit-3 #2): the record's layers
    # verdicts and the receipt's exit_status used to be
    # WRITE-ONLY fields — still_preflight records both, and
    # the seal read neither, so a record claiming layers FAIL
    # sealed exactly like one claiming PASS. A missing layers
    # section is BLOCKED (the writer always emits one); a
    # layer verdict other than PASS is a FAIL.
    #
    # v2.11 Batch 17 (B17-2b; red-team DuckA-F2, executed):
    # the layers read used to sit INSIDE the receipt branch,
    # so stripping the receipt silenced every stored layer
    # FAIL — the one remaining blocked kind (receipt_stripped)
    # was then excused by a loud override and the record
    # sealed over a stored FAIL. The layers read now runs on
    # the receipt-era path whether or not the receipt
    # survived: stored layer verdicts are re-derived facts
    # about the record, not receipt content. (The
    # receipt_stripped excusal itself stays as the Batch 15
    # B3 / Batch 16 S4d H6 boundary — see the batch-17
    # ledger note under B17-2.)
    if _is_receipt_era(preflight):
        layers = preflight.get('layers')
        if not isinstance(layers, dict):
            blocked.append(('layers', P + ' is BLOCKED: the '
                            'bound preflight record carries '
                            'no layers section — the '
                            'writer always emits one (v2.9, '
                            'harvest-7 audit-3 #2)'))
        else:
            for name in D6_GATE_MANIFEST['receipt_layers']:
                if name not in layers:
                    blocked.append(('layers', P + ' is BLOCKED: '
                                    'the bound preflight '
                                    "record's layers carry no '"
                                    + name + "' verdict (v2.9, "
                                    'harvest-7 audit-3 #2)'))
                    break
                if str(layers[name]).upper() != 'PASS':
                    # Lean release contract (2026-12-06):
                    # a verdict standing under a validated
                    # advisory marking is an advisory
                    # finding, reported in the notes, not a
                    # seal failure. Of the receipt layers
                    # only the validator is eligible, and
                    # only through its focal/face audit
                    # (_advisory_marking enforces both).
                    if _advisory_marking(preflight, name):
                        notes.append(
                            P + ': ADVISORY (' + LEAN_RELEASE_CONTRACT
                            + ') — the preflight layer ' + name
                            + ' reports ' + str(layers[name])
                            + '; its findings are recorded in '
                            'the bound preflight record under '
                            '"advisory" and do not block the '
                            'seal')
                    else:
                        fails.append(P + ': the preflight layer '
                                     + name + ' reports '
                                     + str(layers[name]) + ', not '
                                     'PASS — layer verdicts are read '
                                     'at seal time (v2.9, harvest-7 '
                                     'audit-3 #2)')
    if isinstance(receipt, dict):
        if receipt.get('exit_status') != 'complete':
            blocked.append(('exit_status', P + ' is BLOCKED: '
                            'the preflight receipt exit_status '
                            'is ' + repr(receipt.get('exit_status'))
                            + ', not "complete" — the run did '
                            'not finish (v2.9, harvest-7 '
                            'audit-3 #2)'))
        git = receipt.get('git') if isinstance(
            receipt.get('git'), dict) else {}
        if git.get('dirty') is not False:
            blocked.append(('dirty_tree', P + ' is BLOCKED: the '
                            'preflight receipt does not prove a '
                            'clean working tree (git.dirty is '
                            + repr(git.get('dirty')) + ') — '
                            'sealing from a dirty tree is '
                            'refused (v2.7 trust model, H3)'))
        tools_dir, src_dir = _frozen_tools_dir(), _frozen_src_dir()
        recorded_tools = receipt.get('tools') \
            if isinstance(receipt.get('tools'), dict) else {}
        for name in D6_GATE_MANIFEST['receipt_tools']:
            p = _resolve_receipt_tool(tools_dir, src_dir, name)
            now = _digest(p.read_bytes()) if p is not None else None
            if recorded_tools.get(name) != now:
                blocked.append(('stale_tool', P + ' is BLOCKED: '
                                'gate code changed since the '
                                'preflight ran (' + name + ') — '
                                'the receipt is stale; re-run '
                                'the preflight (v2.7 trust model, '
                                'H3/H4)'))
                break
        limits_p = src_dir / 'limits.json'
        if receipt.get('config_sha256') != (
                _digest(limits_p.read_bytes())
                if limits_p.is_file() else None):
            blocked.append(('stale_config', P + ' is BLOCKED: '
                            'the gate config (limits.json) '
                            'changed since the preflight ran — '
                            'the receipt is stale; re-run the '
                            'preflight (v2.7 trust model, H3/H4)'))
        # Batch 16 (H9): the receipt now also binds the
        # DELIVERABLE SPEC (its hash and the spec loader's
        # own hash), the same value the chunk evidence
        # binds at join — one spec across every gate.
        # Present-only comparison: receipts written before
        # this binding existed carry neither field and are
        # not blocked for lacking them (the flat
        # receipt_tools loop above is deliberately NOT
        # extended — it would block every old receipt).
        spec_p = src_dir / 'deliverable-spec.json'
        if receipt.get('spec_sha256') is not None \
                and receipt.get('spec_sha256') != (
                    _digest(spec_p.read_bytes())
                    if spec_p.is_file() else None):
            blocked.append(('stale_spec', P + ' is BLOCKED: '
                            'the deliverable spec changed '
                            'since the preflight ran — the '
                            'receipt is stale; re-run the '
                            'preflight (v2.11 Batch 16, H9)'))
        if 'deliverable_spec.py' in recorded_tools:
            ds_p = tools_dir / 'deliverable_spec.py'
            ds_now = (_digest(ds_p.read_bytes())
                      if ds_p.is_file() else None)
            if recorded_tools.get('deliverable_spec.py') \
                    != ds_now:
                blocked.append(('stale_tool', P + ' is '
                                'BLOCKED: gate code changed '
                                'since the preflight ran '
                                '(deliverable_spec.py) — '
                                'the receipt is stale; '
                                're-run the preflight '
                                '(v2.11 Batch 16, H9)'))
        # Batch 17 (B17-2; Hark S-F6): the H9 pair must
        # AGREE. The writer stamps spec_sha256 and the
        # deliverable_spec.py tool hash together, always;
        # a receipt carrying exactly one of them was
        # stripped of the other — deleting spec_sha256
        # (or the loader tool key) to make a later spec
        # edit invisible is refused here. Both absent is
        # the pre-H9 shape (E10's receipt) and stays
        # tolerated, as H9 designed; both present are
        # value-checked by the two legs above.
        if (receipt.get('spec_sha256') is not None) \
                != ('deliverable_spec.py' in recorded_tools):
            blocked.append(('stale_spec', P + ' is BLOCKED: '
                            'the preflight receipt carries '
                            'only one of the spec binding pair '
                            '(spec_sha256, the '
                            'deliverable_spec.py tool hash) — '
                            'the writer stamps both together, '
                            'so one was stripped after the '
                            'run; re-run the preflight '
                            '(v2.11 Batch 17, B17-2; Hark '
                            'S-F6)'))
        if _is_face_era(preflight):
            # v2.10 (items B + D3): a face-era writer always
            # runs the face-overlap layer and the 540p layout
            # pass and binds both, so their absence means the
            # record was stripped or the writer bypassed —
            # BLOCKED, never downgraded. The face tool's hash
            # verifies inside this era block, NOT in the flat
            # receipt_tools manifest: that loop runs for every
            # receipt-era record and would block pre-face-era
            # records whose receipts predate the tool.
            # (v2.11, Class A1: the era itself now derives
            # from the record's content — _is_face_era.)
            layers = preflight.get('layers')
            face_verdict = (layers.get('face_overlap')
                            if isinstance(layers, dict)
                            else None)
            if face_verdict is None:
                blocked.append(('face_layer', P + ' is '
                                'BLOCKED: the bound preflight '
                                'record is face-era (by its '
                                'content) but its layers carry '
                                'no face_overlap verdict — the '
                                'face-era writer always emits '
                                'one (v2.10, item B)'))
            elif str(face_verdict).upper() != 'PASS':
                # Lean release contract (2026-12-06): a
                # face_overlap verdict standing under a
                # validated advisory marking whose findings
                # cover the record's own face_check content
                # is an advisory finding, reported in the
                # notes. A MISSING verdict stays BLOCKED
                # above: absence is never an advisory pass.
                _fm = _advisory_marking(preflight,
                                        'face_overlap')
                if _fm is not None and _face_advisory_covers(
                        preflight, _fm):
                    notes.append(
                        P + ': ADVISORY (' + LEAN_RELEASE_CONTRACT
                        + ') — the preflight layer face_overlap '
                        'reports ' + str(face_verdict) + '; its '
                        'findings are recorded in the bound '
                        'preflight record under "advisory" and '
                        'do not block the seal')
                else:
                    fails.append(P + ': the preflight layer '
                                 'face_overlap reports '
                                 + str(face_verdict) + ', not PASS '
                                 '— layer verdicts are read at '
                                 'seal time (v2.10, item B)')
            if not isinstance(preflight.get('face_check'),
                              dict):
                blocked.append(('face_layer', P + ' is '
                                'BLOCKED: the bound preflight '
                                'record is face-era (by its '
                                'content) but carries no '
                                'face_check section '
                                '(v2.10, item B)'))
            if not isinstance(
                    preflight.get('manifest_540p_sha256'),
                    str):
                blocked.append(('layout_540p', P + ' is '
                                'BLOCKED: the bound preflight '
                                'record is face-era (by its '
                                'content) but binds no '
                                'manifest_540p_sha256 — the '
                                '540p layout pass is not bound '
                                '(v2.10, D3)'))
            face_tool = tools_dir / 'face_overlap.py'
            face_now = (_digest(face_tool.read_bytes())
                        if face_tool.is_file() else None)
            if recorded_tools.get('face_overlap.py') \
                    != face_now:
                blocked.append(('stale_tool', P + ' is '
                                'BLOCKED: gate code changed '
                                'since the preflight ran '
                                '(face_overlap.py) — the '
                                'receipt is stale; re-run the '
                                'preflight (v2.10, item B)'))
        # 2026-12-04 root fix (H9 pattern): the zoom-framing
        # and EndCard bindings, present-only — see
        # _d6_rootfix_errors. Pre-fix records carry neither
        # half of either pair and are not blocked for
        # lacking them.
        rf_blocked, rf_fails = _d6_rootfix_errors(
            preflight, recorded_tools, tools_dir)
        blocked.extend(rf_blocked)
        fails.extend(rf_fails)
    # Gate repair E6/E3 (2026-12-04): the MANDATORY form
    # of the root-fix bindings runs OUTSIDE the receipt
    # branch, like the C3 re-derivation below — a record
    # stripped of its whole receipt must still face it.
    # Era-gated on the entry's applicability date
    # (ROOTFIX_BINDING_FROM); pre-effective entries are
    # untouched. recorded_tools is re-derived here so a
    # missing receipt reads as an empty binding, which
    # the era check refuses for post-effective entries.
    era_tools = receipt.get('tools') \
        if isinstance(receipt, dict) else None
    era_tools = era_tools if isinstance(era_tools, dict) \
        else {}
    re_blocked, re_fails = _d6_rootfix_era_errors(
        entry, preflight, era_tools, _frozen_tools_dir(),
        ep_num=_episode_number_of_slug(episode))
    blocked.extend(re_blocked)
    fails.extend(re_fails)
    # C3 (Batch 15): window-gate RE-DERIVATION runs
    # whenever the record is receipt-era and its inputs
    # are bound — receipt or no receipt. It used to sit
    # inside the receipt-dict branch, so stripping the
    # receipt silently skipped the one check that
    # recomputes the verdicts; a stripped receipt is now
    # both a BLOCKED by rule (above) AND still faced
    # with the re-derived verdicts, which land in
    # `fails` — outside every override's reach by
    # construction (the override application below
    # excuses BLOCKED keys only).
    if _is_receipt_era(preflight) and sl_file is not None \
            and mf_file is not None:
        tools_dir, src_dir = _frozen_tools_dir(), \
            _frozen_src_dir()
        limits_p = src_dir / 'limits.json'
        gates = preflight.get('window_gates')
        # Re-derivation (H4): recompute the window gates
        # from the bound inputs; the stored sections must
        # agree on status and on the (gate, shot) violation
        # identity set. Non-triviality: a pass over zero
        # shots is not a pass (council reply 1).
        try:
            sys.path.insert(0, str(tools_dir))
            import window_gates as _wg
            shotlist = json.loads(sl_file.read_text(
                encoding='utf-8'))
            manifest = json.loads(mf_file.read_text(
                encoding='utf-8'))
            limits = json.loads(limits_p.read_text(
                encoding='utf-8'))
            derived = _wg.compute(shotlist, manifest,
                                  limits)['window_gates']
        except Exception as exc:  # fail closed, named
            blocked.append(('rederive_failed',
                            P + ' is BLOCKED: window-gate '
                            're-derivation could not run ('
                            + type(exc).__name__ + ': '
                            + str(exc)[:120] + ') (v2.7 trust '
                            'model, H4)'))
            derived = None
        if derived is not None:
            if not derived.get('text_hold', {}).get('checked'):
                fails.append(P + ': window-gate re-derivation '
                             'checked zero texts — a pass '
                             'over empty input is not a pass '
                             '(v2.7 trust model, H4)')
            for gate in D6_GATE_MANIFEST[
                    'required_window_gates']:
                rec_sec = gates.get(gate) \
                    if isinstance(gates, dict) else None
                der_sec = derived.get(gate)
                if not isinstance(rec_sec, dict) \
                        or not isinstance(der_sec, dict):
                    continue
                _count_key = {
                    'plate_lead': 'checked_pairs',
                    'text_hold': 'checked',
                    'band_draw': 'checked',
                    'count_window': 'checked',
                    'first_reveal': 'checked_shots'}.get(gate)
                if str(der_sec.get('status')).upper() \
                        == 'NOT_APPLICABLE' \
                        and str(rec_sec.get('status')).upper() \
                        == 'PASS' \
                        and _count_key \
                        and not rec_sec.get(_count_key):
                    # v2.11 (Class M1, F-42): a pre-v2.11
                    # record calls a subject-less gate
                    # PASS; the re-derivation calls it
                    # NOT_APPLICABLE. The record's own
                    # zero count proves both measured
                    # nothing because there was nothing
                    # to measure — the vocabulary changed,
                    # not the facts. Agreement.
                    continue
                if str(der_sec.get('status')).upper() \
                        == 'INCOMPLETE' \
                        and str(rec_sec.get('status')).upper() \
                        == 'PASS':
                    # v2.11 (Class M1, F-42): the gate
                    # measured nothing on the bound inputs,
                    # so under the status model its verdict
                    # is INCOMPLETE; a pre-v2.11 record
                    # calls that PASS. Agreement cannot be
                    # re-derived — refuse as INCOMPLETE,
                    # not as a data FAIL.
                    fails.append(
                        _check_runner().incomplete_marker(
                            P + ': window_gates.' + gate
                            + ' re-derivation is INCOMPLETE '
                            '(the gate measured nothing on '
                            'the bound inputs) while the '
                            'record claims PASS — agreement '
                            'cannot be re-derived under the '
                            'v2.11 status model (Class M1, '
                            'F-42)'))
                    continue
                if str(rec_sec.get('status')).upper() \
                        != str(der_sec.get('status')).upper():
                    fails.append(
                        P + ': window_gates.' + gate
                        + ' re-derivation disagrees with the '
                        'record (record '
                        + str(rec_sec.get('status'))
                        + ', re-derived '
                        + str(der_sec.get('status'))
                        + ') — stored verdicts are not '
                        'evidence (v2.7 trust model, H4)')
                    continue
                # v2.9 (item 22; audit-4 F8): agreement
                # compares the violation KIND as well as
                # the shot, and text_hold's min margin —
                # v2.7 compared only (gate, shot_id), so a
                # record whose violations differed in kind
                # or whose margin was invented "agreed".
                rec_ids = sorted(
                    (gate, str(v.get('shot_id')),
                     str(v.get('kind')))
                    for v in rec_sec.get('violations') or []
                    if isinstance(v, dict))
                der_ids = sorted(
                    (gate, str(v.get('shot_id')),
                     str(v.get('kind')))
                    for v in der_sec.get('violations') or []
                    if isinstance(v, dict))
                if rec_ids != der_ids:
                    fails.append(
                        P + ': window_gates.' + gate
                        + ' re-derivation finds a different '
                        'violation set than the record '
                        'carries (v2.7 trust model, H4)')
                if gate == 'text_hold':
                    rm = rec_sec.get('min_margin_s')
                    dm = der_sec.get('min_margin_s')
                    if isinstance(rm, (int, float)) \
                            and isinstance(dm, (int, float)) \
                            and abs(rm - dm) > 0.001:
                        fails.append(
                            P + ': window_gates.text_hold '
                            're-derivation finds min_margin_s '
                            + str(dm) + ' but the record '
                            'carries ' + str(rm) + ' — the '
                            'stored margin is not the '
                            'computed one (v2.9, harvest-7 '
                            'audit-4 F8)')

    # Era floors (Batch 15, C3/H13): on a GOVERNED entry,
    # era is a fact about the entry's governance, not a
    # claim the bound record makes about itself. Both
    # floors land in `fails` — structurally outside the
    # override's reach.
    if _is_governed(entry):
        if not _is_receipt_era(preflight) \
                and not _pre_receipt_evidenced(preflight):
            fails.append(
                P + ': the bound preflight record proves '
                'no era in either direction — no receipt-era '
                'content, and no positive pre-receipt '
                'evidence (a writer version stamp below '
                '2.7) either. On a governed entry an '
                'era-less record is a FAIL, never a silent '
                'binding-level pass (v2.11 Batch 15, C3)')
        if _is_receipt_era(preflight) \
                and not _is_face_era(preflight):
            # v2.11 Batch 17 (B17-11a; red-team DuckA-F13):
            # the floor used to fire only when the record's
            # own version stamp was absent or >= 2.10 — the
            # record's self-declared stamp selected the
            # regime, so stamping "2.7"/"2.9" silenced it.
            # The floor is UNCONDITIONAL now: a governed
            # entry binding a receipt-era record binds a
            # record the current writer produced, and the
            # current writer always emits face-era content.
            # The stamp is reported, never consulted.
            fails.append(
                P + ': the bound preflight record is '
                'receipt-era but carries no face-era '
                'content — under the current regime the '
                'writer always emits face-era content, '
                'whatever version stamp the record carries '
                '(stamp ' + repr(preflight.get('version'))
                + ' is not consulted) — the face fields '
                'were stripped or the writer was bypassed; '
                'a face FAIL cannot be edited into silence '
                '(v2.11 Batch 15, H13; v2.11 Batch 17, '
                'B17-11)')
    # v2.11 (Class A1, control row A1b): the narration the
    # samples were gated on is re-derived at seal time — the
    # preflight record's narration_sha256 is recomputed from
    # the locked narration (the caller supplies its digest).
    # A mismatch is a re-derivation contradiction (FAIL); a
    # receipt-era record with no narration binding is BLOCKED
    # (reason key narration_unbound, excusable like the other
    # BLOCKED reasons). Pre-receipt records are exempt by
    # content era.
    verdict = _narration_verdict(preflight, narration_sha256)
    if verdict == 'unbound':
        blocked.append(('narration_unbound',
                        P + ' is BLOCKED: the bound preflight '
                        'record is receipt-era (by its content) '
                        'but carries no narration_sha256 — the '
                        'narration its samples were gated on '
                        'is unbound (v2.11, Class A1, item 11)'))
    elif verdict == 'mismatch':
        fails.append(P + ': the preflight record\'s '
                     'narration_sha256 ('
                     + str(preflight.get('narration_sha256'))[:12]
                     + '…) does not match the locked narration '
                     'recomputed at seal time ('
                     + str(narration_sha256)[:12] + '…) — the '
                     'samples were gated on a different '
                     'narration than the one that was locked '
                     '(v2.11, Class A1, item 11)')
    # v2.11 (Class A1, item 3): the face verdict is derived
    # from the face_check content — recorded violations FAIL
    # under any stored layer verdict, and adjudicated
    # depictions stand only as hash-bound receipts naming a
    # decider, a scope and an expiry. Lean release contract
    # (2026-12-06): under a validated advisory marking whose
    # findings cover this content, the FINDING legs of the
    # derivation are advisory (see _face_content_errors);
    # the adjudication-receipt legs stay strict.
    if _is_face_era(preflight):
        _fm = _advisory_marking(preflight, 'face_overlap')
        fails.extend(_face_content_errors(
            entry, base, preflight,
            advisory_face=_fm is not None
            and _face_advisory_covers(preflight, _fm)))
    # H6 + v2.9 (item 10): loud overrides excuse BLOCKED items
    # bound to this record's file hash — never FAILs, and
    # (new) only the reason keys the row names in "excuses".
    # A row without an "excuses" list excuses NOTHING: the
    # v2.7 wholesale clearance let a single override erase
    # every blocked reason at once (audit-4 F7).
    # (`notes` is initialised at the top of this function —
    # the advisory legs above append to the same list.)
    if blocked:
        binding = entry.get('preflight')
        want = binding.get('sha256') if isinstance(
            binding, dict) else None
        excused = set()
        _ov_rows, _ov_malformed = _load_overrides_checked(base)
        # Batch 17 (B17-2; Hark S-medium): an entry
        # carrying the overrides binding honors the file
        # only as it stood at seal time. A changed (or
        # newly created, or deleted) overrides.json makes
        # its rows inert for this entry — the excusals
        # the seal was granted are the ones recorded
        # then, not ones appended afterwards. Entries
        # sealed before the binding existed carry no
        # stamp and keep the old behavior.
        if 'overrides_sha256' in entry:
            _ov_now = None
            _ov_path = Path(base) / 'overrides.json' \
                if base is not None else None
            if _ov_path is not None and _ov_path.is_file():
                try:
                    _ov_now = _digest(_ov_path.read_bytes())
                except OSError:
                    _ov_now = None
            if _ov_now != entry.get('overrides_sha256'):
                _ov_rows = []
                notes.append(
                    'overrides.json changed after this '
                    'entry was sealed — its rows are inert '
                    'for this entry (v2.11 Batch 17, '
                    'B17-2; Hark S-medium)')
        if _ov_malformed:
            fails.append(_check_runner().incomplete_marker(
                P + ': the packet overrides.json is present but '
                'unreadable or malformed, so the loud-override '
                'excusal check could not run (v2.11, Class M1, '
                'F-14)'))
        for row in _ov_rows:
            if isinstance(row, dict) and row.get('gate') == 'D6' \
                    and want is not None \
                    and row.get('preflight_sha256') == want:
                # Round 6 (re-attack A class 7): a D6 row
                # binds to EPISODE and EXPIRY, like every
                # other waiver surface in this file (the
                # register requires a parseable expires —
                # "no expiry, no waiver"; face rows treat
                # a past expiry as void). Before this
                # round the excusal read neither field:
                # an expired row, a row written for
                # another episode, and a row with no
                # expiry at all excused exactly like a
                # live one. A row that fails either
                # binding is INERT for this entry and is
                # named in the notes — loud, not silent.
                if episode is None \
                        or row.get('episode') != episode:
                    notes.append(
                        'D6 override row ('
                        + str(row.get('by')) + ', '
                        + str(row.get('date'))
                        + ') is inert for this entry: it '
                        'does not name this episode ('
                        + str(episode) + ') — an override '
                        'binds to the episode it was '
                        'written for (gate fix round 6)')
                    continue
                _exp = _parse_date(row.get('expires'))
                if _exp is None:
                    notes.append(
                        'D6 override row ('
                        + str(row.get('by')) + ', '
                        + str(row.get('date'))
                        + ') is inert for this entry: it '
                        'carries no parseable expiry — no '
                        'expiry, no waiver (gate fix '
                        'round 6)')
                    continue
                _entry_date = _parse_date(entry.get('date')) \
                    or _today()
                if _exp < _entry_date:
                    notes.append(
                        'D6 override row ('
                        + str(row.get('by')) + ', '
                        + str(row.get('date'))
                        + ') is inert for this entry: it '
                        'expired on ' + str(row.get('expires'))
                        + ', before the entry date '
                        + str(entry.get('date'))
                        + ' (gate fix round 6)')
                    continue
                exc = row.get('excuses')
                if isinstance(exc, list) and exc:
                    keys = {str(x) for x in exc}
                    excused |= keys
                    notes.append('D6 BLOCKED items ('
                                 + ', '.join(sorted(keys))
                                 + ') overridden by loud '
                                 'override (' + str(row.get('by'))
                                 + ', ' + str(row.get('date'))
                                 + '): ' + str(row.get('reason')))
        # Batch 16 (Class S, verify-c C3(ii)): an
        # override excuses only excuses — some BLOCKED
        # keys are not excuses but missing SUBSTANCE:
        # unbound inputs, missing gate sections, a
        # missing layers section, an unbound narration,
        # stripped face/layout bindings, a failed
        # re-derivation. Excusing those never created
        # the missing thing; it only silenced the
        # report (the Batch 15 construction flipped a
        # scene_sample FAIL to PASS with overrides
        # naming exactly these keys). They are
        # NON-EXCUSABLE: an override row naming one is
        # inert for it. Staleness keys (stale_tool,
        # stale_config, dirty_tree, exit_status,
        # receipt_stripped) stay excusable — they are
        # the override's legitimate domain (a named
        # human accepting a named staleness), and the
        # Batch 15 B3 boundary stands: excusing
        # receipt_stripped never touches the re-derived
        # FAILs, which live in `fails`.
        NON_EXCUSABLE = {'inputs', 'gate_sections',
                         'layers', 'narration_unbound',
                         'face_layer', 'layout_540p',
                         'rederive_failed',
                         # Round 4 (fourth re-attack, V1):
                         # the root-fix bindings are missing
                         # SUBSTANCE in the same sense — a
                         # stripped layer verdict / tool
                         # hash / catalogue binding is not a
                         # staleness a human can accept, it
                         # is the gate never having run; and
                         # a catalogue hash that disagrees
                         # with the canonical catalogue is
                         # the E3 substitution the binding
                         # exists to refuse. One override
                         # row naming these keys cleared all
                         # five era refusals on a stripped
                         # record before this round.
                         'rootfix_binding', 'stale_catalogue',
                         # Round 6 (re-attack A class 6):
                         # the root-fix tools' staleness
                         # carries its own key,
                         # 'rootfix_stale_tool'. The
                         # receipt tools' 'stale_tool'
                         # stays excusable (the override's
                         # legitimate domain), but a stale
                         # ROOT-FIX gate is the gate-fix
                         # machinery itself: an unsigned
                         # row excusing it would let any
                         # later gate fix be silently
                         # un-applied to a record sealed
                         # against the old code.
                         'rootfix_stale_tool'}
        blocked = [(key, msg) for key, msg in blocked
                   if key in NON_EXCUSABLE
                   or key not in excused]
    # W7 (v2.12 chart re-landing; شورا ruling 2026-12-03,
    # remedy (a)): a fully-bound D6 register row may waive
    # EXACTLY the receipt-staleness findings inside its bound
    # four-file surface — the validate_shotlist.py /
    # build_stills_pack.py / layout.mjs tool staleness and
    # the limits.json config staleness — and only after the
    # verification in _d6_register_waiver re-proves every
    # bound identity against the record, the receipt, the
    # files on disk and the evidence bundle. Any other
    # BLOCKED item, and any staleness beyond the bound set,
    # stands. The waived findings leave as a loud note (the
    # check prints them as WAIVED via public_waiver_notes);
    # the receipt is never described as fresh.
    if blocked:
        blocked, _waiver_note = _d6_waive_staleness(
            blocked, entry, preflight, record_path, episode)
        if _waiver_note:
            notes.append(_waiver_note)
    if already_sealed and blocked:
        # Verification round-2 Batch 1: gate-code /
        # config / spec staleness alone never
        # invalidates an already-sealed scene_sample
        # (see _entry_already_sealed). The receipt was
        # fresh when the stage sealed; a later edit to
        # a gate tool is not a defect in the sealed
        # stage and demands no re-run and no waiver.
        # Every other BLOCKED key (missing substance,
        # root-fix bindings, dirty tree, stripped
        # receipt) and every FAIL stands exactly as
        # before, and a new/re-recorded entry faces
        # staleness in full.
        stale = [(k, m) for k, m in blocked
                 if k in ('stale_tool', 'stale_config',
                          'stale_spec')]
        if stale:
            blocked = [(k, m) for k, m in blocked
                       if k not in ('stale_tool',
                                    'stale_config',
                                    'stale_spec')]
            notes.append(
                'D6 receipt staleness (' + ', '.join(
                    sorted({k for k, _m in stale}))
                + ') does not invalidate the already-'
                'sealed scene_sample entry: gate code '
                'changed after the seal (verification '
                'round-2 Batch 1)')
    return [msg for _key, msg in blocked], fails, notes


# --- W7: the D6 register-waiver path (v2.12 chart re-landing;
# شورا ruling 2026-12-03, remedy (a)) ---
# The D15 path (_d15_waiver_errors) validates a register row's
# rule, scope and expiry. A D6 staleness waiver needs more:
# the finding is a hash mismatch between a sealed receipt and
# the gate files on disk, so the row must bind the mismatch
# itself — the exact records and preflight bindings, the
# causing commits, the bound files' before/after hashes and a
# digest of the evidence bundle — and the checker VERIFIES
# every bound value at check time. A D6 row without the full
# binding set is inert: it waives nothing, exactly as if the
# row were absent. The bound set is the FULL staleness surface
# of the finding it waives: the admission that caused it
# changed four receipt-bound files (the trust check breaks at
# the first mismatch, so only two were ever REPORTED, but a
# row binding a subset must NOT waive — the surface check
# below requires every stale item on the record to be inside
# the bound set). The files' receipt-side identities are the
# receipt's tools entries (validate_shotlist.py,
# build_stills_pack.py, layout.mjs) and its config_sha256
# (limits.json).
D6_STALENESS_TOOL_PATH = ('TOOLCHAIN/FROZEN_FORMAT_V1/tools/'
                          'validate_shotlist.py')
D6_STALENESS_CONFIG_PATH = 'TOOLCHAIN/FROZEN_FORMAT_V1/src/limits.json'
D6_STALENESS_PACK_PATH = ('TOOLCHAIN/FROZEN_FORMAT_V1/tools/'
                          'build_stills_pack.py')
D6_STALENESS_LAYOUT_PATH = 'TOOLCHAIN/FROZEN_FORMAT_V1/src/layout.mjs'
D6_STALENESS_FILE_PATHS = frozenset({
    D6_STALENESS_TOOL_PATH, D6_STALENESS_CONFIG_PATH,
    D6_STALENESS_PACK_PATH, D6_STALENESS_LAYOUT_PATH})
# The bound TOOL files' receipt-side names (the config file's
# receipt identity is config_sha256, checked separately).
D6_STALENESS_TOOL_NAMES = {
    D6_STALENESS_TOOL_PATH: 'validate_shotlist.py',
    D6_STALENESS_PACK_PATH: 'build_stills_pack.py',
    D6_STALENESS_LAYOUT_PATH: 'layout.mjs',
}
_HEX64 = re.compile(r'^[0-9a-f]{64}$')
_HEX40 = re.compile(r'^[0-9a-f]{40}$')


def _bundle_digest(bundle_dir):
    """SHA-256 over a directory's contents: one
    '<relative path>  <file sha256>' line per regular file,
    sorted by relative path. None when the directory is
    missing or holds no files — an absent or empty bundle
    proves nothing."""
    if not isinstance(bundle_dir, Path) or not bundle_dir.is_dir():
        return None
    lines = []
    for p in sorted(bundle_dir.rglob('*')):
        if p.is_file() and not p.is_symlink():
            lines.append(p.relative_to(bundle_dir).as_posix()
                         + '  ' + _digest(p.read_bytes()))
    if not lines:
        return None
    return _digest(('\n'.join(lines) + '\n').encode('utf-8'))


def _d6_staleness_binding(row):
    """The row's ``d6_staleness`` binding, or None when the
    row does not carry the FULL binding set (an incomplete
    row is inert — treated as no waiver, never as a partial
    one). The set: the exact records (repository-relative
    state-record path, scene_sample stage, episode slug,
    sealed preflight binding hash), the causing admission
    commits, ALL FOUR bound files with before/after SHA-256,
    and the evidence bundle's path + content digest. A row
    whose files list binds only a subset of the four (or any
    other path) does not carry the full set and is inert.
    A DUPLICATED entry in either binding list — the same
    file path twice in ``files``, the same state record
    twice in ``records`` — is likewise inert (migration
    step 4, hardening H1): the lists are never collapsed
    through a set or dict that could silently keep one of
    two contradictory entries (the Codex construction: a
    prepended duplicate carrying a wrong hash waived
    because the set/dict kept only the correct one)."""
    if not isinstance(row, dict):
        return None
    b = row.get('d6_staleness')
    if not isinstance(b, dict):
        return None
    records = b.get('records')
    if not isinstance(records, list) or not records:
        return None
    seen_records = set()
    for item in records:
        if not isinstance(item, dict):
            return None
        if not isinstance(item.get('state_record'), str) \
                or not item['state_record'].strip():
            return None
        if item.get('stage') != 'scene_sample':
            return None
        if not isinstance(item.get('episode'), str) \
                or not item['episode'].strip():
            return None
        if not _HEX64.match(str(item.get('preflight_sha256')
                                or '')):
            return None
        if item['state_record'] in seen_records:
            return None
        seen_records.add(item['state_record'])
    commits = b.get('causing_commits')
    if not isinstance(commits, list) or not commits:
        return None
    if any(not _HEX40.match(str(c or '')) for c in commits):
        return None
    files = b.get('files')
    if not isinstance(files, list):
        return None
    paths = set()
    for f in files:
        if not isinstance(f, dict):
            return None
        if f.get('path') not in D6_STALENESS_FILE_PATHS:
            return None
        if not _HEX64.match(str(f.get('before_sha256') or '')) \
                or not _HEX64.match(str(f.get('after_sha256')
                                       or '')):
            return None
        if f['path'] in paths:
            return None
        paths.add(f['path'])
    if paths != D6_STALENESS_FILE_PATHS:
        return None
    if not isinstance(b.get('evidence_bundle'), str) \
            or not b['evidence_bundle'].strip():
        return None
    if not _HEX64.match(str(b.get('evidence_digest') or '')):
        return None
    return b


def _d6_staleness_surface_ok(binding, receipt, root):
    """The receipt's whole staleness surface is EXACTLY the
    bound set: for every bound file the receipt recorded the
    BEFORE hash and the file on disk now hashes to the AFTER
    hash, and every OTHER receipt-bound tool/config value
    still matches the file on disk — a later edit anywhere
    else in the gate surface is a different staleness, and
    this waiver does not reach it. A record whose staleness
    extends beyond the bound set is NOT waived, and neither
    is a record whose bound files are not all stale in
    exactly the bound way. The binding's file list is
    duplicate-free by construction (the binding validator
    rejects duplicates, hardening H1), so the dict below
    collapses nothing. Every bound TOOL is additionally
    resolved through the ONE canonical resolver the trust
    loop uses (hardening H2, migration step 4): the file
    the resolver selects for the bound name must BE the
    registered bound path — a planted tools/<name> shadow
    (which the trust loop, resolving tools-dir-first, would
    hash instead of the src/ file) makes the surface check
    fail, never waives."""
    files = {f['path']: f for f in binding['files']}
    recorded_tools = receipt.get('tools') \
        if isinstance(receipt.get('tools'), dict) else {}

    def _now(rel):
        p = root / rel
        return _digest(p.read_bytes()) if p.is_file() else None

    tools_dir = root / 'TOOLCHAIN' / 'FROZEN_FORMAT_V1' / 'tools'
    src_dir = root / 'TOOLCHAIN' / 'FROZEN_FORMAT_V1' / 'src'
    for path, name in D6_STALENESS_TOOL_NAMES.items():
        bound = files[path]
        resolved = _resolve_receipt_tool(tools_dir, src_dir,
                                         name)
        if resolved is None \
                or resolved.relative_to(root).as_posix() != path:
            return False
        if recorded_tools.get(name) != bound['before_sha256']:
            return False
        if _now(path) != bound['after_sha256']:
            return False
    conf_b = files[D6_STALENESS_CONFIG_PATH]
    if receipt.get('config_sha256') != conf_b['before_sha256']:
        return False
    if _now(D6_STALENESS_CONFIG_PATH) != conf_b['after_sha256']:
        return False
    bound_names = set(D6_STALENESS_TOOL_NAMES.values())
    for name in D6_GATE_MANIFEST['receipt_tools']:
        if name in bound_names:
            continue
        p = _resolve_receipt_tool(tools_dir, src_dir, name)
        now = _digest(p.read_bytes()) if p is not None else None
        if recorded_tools.get(name) != now:
            return False
    if 'deliverable_spec.py' in recorded_tools:
        p = tools_dir / 'deliverable_spec.py'
        now = _digest(p.read_bytes()) if p.is_file() else None
        if recorded_tools.get('deliverable_spec.py') != now:
            return False
    if receipt.get('spec_sha256') is not None:
        p = src_dir / 'deliverable-spec.json'
        now = _digest(p.read_bytes()) if p.is_file() else None
        if receipt.get('spec_sha256') != now:
            return False
    if 'face_overlap.py' in recorded_tools:
        p = tools_dir / 'face_overlap.py'
        now = _digest(p.read_bytes()) if p.is_file() else None
        if recorded_tools.get('face_overlap.py') != now:
            return False
    return True


def _d6_register_waiver(entry, receipt, record_path,
                        episode=None, today=None):
    """Whether a fully-bound register row waives THIS
    record's D6 receipt staleness — VERIFIED, not merely
    read. Returns (row, record_binding) or None. Every leg
    must hold: the register loads clean; a rule-D6 row
    carries the full binding set; the row is unexpired
    TODAY (the expiry governs the authorization to waive
    the finding, judged at check time — شورا ruling
    2026-12-03) and its expiry reaches no further than
    WAIVER_HORIZON beyond today (round 8, G-NEW: a
    far-future expiry is a permanent waiver in disguise
    and is inert); the row names this exact record (its
    register-relative path), this episode and the entry's
    sealed preflight binding; the receipt recorded the
    bound BEFORE hashes and the files on disk hash to the
    bound AFTER hashes, with no other staleness anywhere
    in the receipt's surface; and the evidence bundle
    exists at the named path with the bound digest. Any
    failure is None — the finding stands unwaived."""
    if not isinstance(entry, dict) \
            or not isinstance(receipt, dict):
        return None
    if record_path is None:
        return None
    relpath = _record_relpath(record_path)
    if relpath is None:
        return None
    binding = entry.get('preflight')
    want = binding.get('sha256') if isinstance(binding, dict) \
        else None
    if not isinstance(want, str):
        return None
    if today is None:
        today = date.today()
    by_id, errors = _load_register()
    if errors or not by_id:
        return None
    root = _register_path().resolve().parents[1]
    for rid in sorted(by_id):
        row = by_id[rid]
        if row.get('rule') != 'D6':
            continue
        bound = _d6_staleness_binding(row)
        if bound is None:
            continue
        expires = _parse_date(row.get('expires'))
        if expires is None or today > expires:
            continue
        if expires > today + WAIVER_HORIZON:
            # Round 8 (G-NEW): beyond the horizon the
            # row is inert — it waives nothing today.
            continue
        match = None
        for item in bound['records']:
            if item['state_record'] == relpath \
                    and item['stage'] == 'scene_sample':
                match = item
                break
        if match is None:
            continue
        if episode is not None \
                and match['episode'] != episode:
            continue
        if match['preflight_sha256'] != want:
            continue
        if not _d6_staleness_surface_ok(bound, receipt, root):
            continue
        if _bundle_digest(root / bound['evidence_bundle']) \
                != bound['evidence_digest']:
            continue
        return row, match
    return None


def _d6_waive_staleness(blocked, entry, preflight,
                        record_path, episode):
    """Apply the W7 register path to the surviving BLOCKED
    (key, message) pairs: only the bound staleness findings
    — stale_tool naming one of the three bound tool files
    (validate_shotlist.py, build_stills_pack.py, layout.mjs),
    and stale_config — may leave, and only when
    _d6_register_waiver verifies the FULL four-file surface.
    The trust loop breaks at the first stale tool, so in
    practice one stale_tool pair is present; the surface
    verification behind it covers all four files regardless.
    Returns (kept, note)."""
    receipt = preflight.get('receipt') \
        if isinstance(preflight, dict) else None
    if not isinstance(receipt, dict):
        return blocked, None

    def _is_target(pair):
        key, msg = pair
        if key == 'stale_config':
            return True
        return key == 'stale_tool' and any(
            '(' + name + ')' in msg
            for name in D6_STALENESS_TOOL_NAMES.values())

    if not any(_is_target(p) for p in blocked):
        return blocked, None
    found = _d6_register_waiver(entry, receipt, record_path,
                                episode=episode)
    if found is None:
        return blocked, None
    row, _match = found
    kept = [p for p in blocked if not _is_target(p)]
    note = ('D6 receipt staleness (validate_shotlist.py, '
            'limits.json, build_stills_pack.py, layout.mjs) '
            'waived under exceptions register '
            'row ' + str(row.get('id')) + ' (rule D6, '
            'expires ' + str(row.get('expires')) + ') — the '
            'receipt is stale, not fresh; the mismatch '
            'stands as waived debt (v2.12 chart re-landing, '
            'W7)')
    return kept, note


def _seal_diff(entry, base, preflight, overridden_notes):
    """H4/H8: the human-readable seal summary stored on the
    entry — gates verified and how, the gate config hash,
    overrides applied, na answers. Drift is caught when it is
    visible."""
    receipt = preflight.get('receipt') \
        if isinstance(preflight, dict) else None
    na = [item.get('rule') for item in entry.get('attestations') or []
          if isinstance(item, dict)
          and str(item.get('status', '')).lower().startswith('na')]
    # v2.9 (item 22; audit-3 #4, audit-4 F8): 'rederived'
    # claims window_gates only when a re-derivation can
    # actually have run — a receipt exists AND both bound
    # input hashes resolve in the packet. The v2.7 diff
    # claimed it whenever a receipt existed, even when the
    # re-derivation had been skipped.
    rederived = []
    asset_overrides = []
    diff_incomplete = []
    if isinstance(preflight, dict):
        sl_file = _find_packet_file_by_hash(
            base, preflight.get('shotlist_sha256'))
        mf_file = _find_packet_file_by_hash(
            base, preflight.get('manifest_sha256'))
        if isinstance(receipt, dict) \
                and sl_file is not None and mf_file is not None:
            rederived = list(D6_GATE_MANIFEST['rederive'])
        if sl_file is not None:
            try:
                _sl = json.loads(sl_file.read_text(
                    encoding='utf-8'))
                asset_overrides = sorted(
                    s['shot_id'] for s in _sl.get('shots', [])
                    if isinstance(s, dict)
                    and ((s.get('props') or {}).get(
                        'asset_override') or '').strip()
                    and s.get('shot_id'))
            except (OSError, ValueError):
                # v2.11 (Class M1, F-16): the bound shotlist
                # cannot be read, so the summary's
                # asset-override list is UNDERIVED — say so
                # in the stored summary instead of silently
                # claiming none. (The D6 trust check re-reads
                # the same inputs independently and BLOCKs
                # when they do not resolve.)
                asset_overrides = []
                diff_incomplete.append(
                    _check_runner().incomplete_marker(
                        'seal summary: the bound shotlist '
                        'could not be read, so its '
                        'asset_override list could not be '
                        'derived (v2.11, Class M1, F-16)'))
    register = _register_path()
    return {
        'gates_verified': list(
            D6_GATE_MANIFEST['required_window_gates']),
        'rederived': rederived,
        'asset_overrides': asset_overrides,
        'exceptions_register': {
            'path': str(register),
            'sha256': (_digest(register.read_bytes())
                       if register.is_file() else None)},
        'receipt': ('verified' if isinstance(receipt, dict)
                    else 'absent (receipt-era record; binding '
                           'level refused — see overrides)'
                    if _is_receipt_era(preflight)
                    else 'absent (pre-receipt record; binding-level '
                           'verification)'),
        'config_sha256': (receipt.get('config_sha256')
                          if isinstance(receipt, dict) else None),
        'overrides_applied': list(overridden_notes),
        'na_rules': na,
        'incomplete': diff_incomplete,
        # v2.11 (Class A1, item 3): the DERIVED face status —
        # present only for face-era records. ADJUDICATED is a
        # visible non-PASS status: the depiction receipts
        # stood, and the summary says so instead of folding
        # them into a plain PASS.
        'face_status': (_derived_face_status(
            preflight, base, entry)
            if isinstance(preflight, dict)
            and _is_face_era(preflight) else None),
    }


def _d15_waiver_errors(entry, record_path=None):
    """Whether a valid register row waives D15 for this entry.

    Returns [] when a waiver stands, else the reasons it does
    not. A waiver stands the way the 'waived' attestation path
    validates it (_waiver_errors): the row covers rule D15, is
    unexpired on the entry's applicability date, carries a named
    human owner (the register's structural validation refuses
    an ownerless row), and names THIS episode's state record,
    scoped to the scene_sample stage where the row is
    stage-scoped (scoping never depends on environment state,
    and a check invoked without the record's path fails the
    claim closed — v2.6, red-team C4). The entry may name its
    row in ``d15_waiver``
    (or ``asset_mix_waiver``); otherwise any D15 row in the
    register is tried — an era-bound story's waiver is a
    register fact, not an attestation.
    """
    named = entry.get('d15_waiver') or entry.get('asset_mix_waiver')
    if isinstance(named, str) and named.strip():
        return _waiver_errors('scene_sample', 'D15',
                              {'waiver': named}, entry,
                              record_path=record_path)
    by_id, errors = _load_register()
    if errors:
        return ['the exceptions register is defective: '
                + '; '.join(errors)]
    candidates = [rid for rid, row in by_id.items()
                  if row.get('rule') == 'D15']
    if not candidates:
        return ['no row of the exceptions register covers D15']
    reasons = []
    for rid in sorted(candidates):
        errs = _waiver_errors('scene_sample', 'D15',
                              {'waiver': rid}, entry,
                              record_path=record_path)
        if not errs:
            return []
        reasons.extend(errs)
    return reasons


def _d12_is_machine(entry, ep_num=None):
    """Whether D12 binds `entry` as a machine rule:
    governed, and the entry's production (declared)
    date is on/after D12_MEASUREMENT_FROM — the D13
    era discipline ("entries dated on or after"),
    judged on the declared date the backfill rules
    already police (monotone, never future, a gap to
    the seal over the tolerance only on a register
    row). The era keys on when the samples were MADE,
    not on when a later chain happened to record them:
    a first-seal keying would make every historical
    chain re-recorded after the era date suddenly owe
    a measurement its production never took. An entry
    with neither a declared date nor a parseable seal
    binds (fail closed). Programme item (k): from
    D12_MEASUREMENT_FROM_EPISODE the episode key
    decides whenever the record carries an episode
    identity — the same "when the samples were made"
    fact, read off the episode instead of the calendar
    (E14's samples, made 2026-12-04, are the first
    measured set under both keys)."""
    if not _is_governed(entry):
        return False
    day = _parse_date(entry.get('date'))
    if day is None:
        moment, _ts = _first_seal(entry)
        day = moment.date() if moment is not None else None
    return _era_reached(day, D12_MEASUREMENT_FROM, ep_num,
                        D12_MEASUREMENT_FROM_EPISODE, none=True)


def _sample_era_date(entry):
    """The date the sample-path eras key to for `entry`:
    the declared production date, falling back to the
    first seal — the _d12_is_machine keying (when the
    samples were MADE, not when a later chain happened
    to record them). None when neither parses."""
    day = _parse_date(entry.get('date'))
    if day is None:
        moment, _ts = _first_seal(entry)
        day = moment.date() if moment is not None else None
    return day


def _sample_web_review_removed(entry, ep_num=None):
    """Whether the sample-stage web review no longer
    binds `entry` (programme item (m)): its era date is
    on/after SAMPLE_WEB_REVIEW_REMOVED_FROM. An entry
    whose date cannot be determined cannot prove it was
    made under the new path, so the review still binds
    (fail closed). Programme item (k): from
    SAMPLE_WEB_REVIEW_REMOVED_FROM_EPISODE the episode
    key decides whenever the record carries an episode
    identity."""
    day = _sample_era_date(entry)
    return _era_reached(day, SAMPLE_WEB_REVIEW_REMOVED_FROM,
                        ep_num,
                        SAMPLE_WEB_REVIEW_REMOVED_FROM_EPISODE,
                        none=False)


def _sample_manifest_binds(entry, ep_num=None):
    """Whether the D12 completion-manifest consumption
    binds `entry` (programme item (e)): its era date is
    on/after SAMPLE_MANIFEST_FROM. An entry whose date
    cannot be determined binds (fail closed — the
    _d12_is_machine posture). Programme item (k): from
    SAMPLE_MANIFEST_FROM_EPISODE the episode key
    decides whenever the record carries an episode
    identity."""
    day = _sample_era_date(entry)
    return _era_reached(day, SAMPLE_MANIFEST_FROM, ep_num,
                        SAMPLE_MANIFEST_FROM_EPISODE, none=True)


def _d12_probe(path):
    """ffprobe the samples file: (width, height, fps,
    duration_s) or None when the probe cannot run.
    Delegates to sample_windows.probe_media — the one
    probe implementation the builder and the seal share."""
    probe = _sample_windows().probe_media(path)
    if probe is None:
        return None
    return (probe['width'], probe['height'], probe['fps'],
            probe['duration_s'])


def _d12_machine_errors(entry, base=None, ep_num=None):
    """D12 as a machine rule (v2.12 item 6 remainder).

    The rule text names three 20-second samples
    (beginning, middle, end) at 960x540. As an
    attestation it measured nothing — E12's record
    declared 1920x1080 and was marked done. For entries
    in the measurement era the samples are MEASURED:
    the scene-sample record's ``deliverable`` block
    names the samples file by SHA-256 with its declared
    resolution, fps, frames, duration, episode duration
    and the three excerpt windows; the gate finds the
    file in the packet by hash and probes it. A missing
    record, block or file is BLOCKED; a probed value
    that breaks the rule, or a declaration that
    disagrees with the probe, is a FAIL — the
    declaration is never the measurement.
    """
    if not _d12_is_machine(entry, ep_num=ep_num):
        return []
    P = "stage 'scene_sample' D12"
    if base is None:
        return [P + ' is BLOCKED: no packet base was '
                'given, so the samples cannot be measured '
                '(docs/STAGE_RULES.md, D12)']
    doc = None
    try:
        doc = json.loads(_artifact_path(
            base, entry.get('artifact')).read_text(
                encoding='utf-8'))
    except (OSError, ValueError):
        doc = None
    if not isinstance(doc, dict):
        return [P + ' is BLOCKED: the scene-sample record '
                'is not readable, so its declared samples '
                'cannot be measured (docs/STAGE_RULES.md, '
                'D12)']
    d = doc.get('deliverable')
    fields = ('file', 'sha256', 'resolution', 'fps',
              'frames', 'duration_s', 'episode_duration_s',
              'excerpts')
    if not isinstance(d, dict) or any(
            d.get(f) is None for f in fields) \
            or not isinstance(d.get('excerpts'), list):
        return [P + ' is BLOCKED: the scene-sample '
                'record\'s deliverable block does not '
                'carry the D12 measurement fields (file, '
                'sha256, resolution, fps, frames, '
                'duration_s, episode_duration_s, '
                'excerpts) — the samples cannot be '
                'measured (docs/STAGE_RULES.md, D12)']
    samples = _find_packet_file_by_hash(base, d['sha256']) \
        if isinstance(d['sha256'], str) else None
    if samples is None:
        return [P + ' is BLOCKED: the samples file the '
                'record names by SHA-256 is not present '
                'in the packet — the measurement cannot '
                'be taken (docs/STAGE_RULES.md, D12)']
    probe = _d12_probe(samples)
    if probe is None:
        return [P + ' is BLOCKED: ffprobe could not '
                'measure the samples file '
                '(docs/STAGE_RULES.md, D12)']
    width, height, fps, duration = probe
    errors = []

    def fail(msg):
        errors.append(P + ': ' + msg
                      + ' (docs/STAGE_RULES.md, D12)')

    if (width, height) != (D12_SAMPLE_WIDTH,
                            D12_SAMPLE_HEIGHT):
        fail(f'the samples measure {width}x{height}, not '
             f'the {D12_SAMPLE_WIDTH}x{D12_SAMPLE_HEIGHT} '
             f'the rule names')
    if abs(fps - D12_SAMPLE_FPS) > 0.01:
        fail(f'the samples measure {fps:.2f} fps, not '
             f'{D12_SAMPLE_FPS}')
    # The expected total FOLLOWS FROM THE DECLARED WINDOWS
    # (2026-12-06): the beginning and end excerpts are
    # frame-exact 20 s, but the middle window's length is
    # whatever the cue snap makes it — E15's is 28.71 s
    # over one unbroken cue, so the samples file measures
    # 68.71 s, and the flat 60 s demand refused the sample
    # builder's own sanctioned output (the same
    # contradiction validate_windows carried). When the
    # record's excerpts parse to three numeric windows
    # their sum is the expected total; the constant stands
    # only for a record whose excerpts do not parse (the
    # 'exactly three' failure below covers that record).
    declared_total = D12_SAMPLE_TOTAL_S
    raw_excerpts = d.get('excerpts')
    if isinstance(raw_excerpts, list) \
            and len(raw_excerpts) == 3 \
            and all(isinstance(ex, dict)
                    and isinstance(ex.get('start_s'),
                                   (int, float))
                    and isinstance(ex.get('end_s'),
                                   (int, float))
                    for ex in raw_excerpts):
        declared_total = sum(
            float(ex['end_s']) - float(ex['start_s'])
            for ex in raw_excerpts)
    if abs(duration - declared_total) > 1.5:
        fail(f'the samples measure {duration:.2f}s, not '
             f'the total the declared excerpt windows '
             f'give ({declared_total:.2f}s in total)')
    declared_res = str(d['resolution']).replace('×', 'x')
    if declared_res != f'{width}x{height}':
        fail(f'the record declares resolution '
             f'{d["resolution"]} but the file measures '
             f'{width}x{height} — the declaration is not '
             f'the measurement (the E12 shape: declared '
             f'1920x1080, marked done)')
    if d['fps'] != round(fps):
        fail(f'the record declares fps {d["fps"]} but '
             f'the file measures {fps:.2f}')
    if not isinstance(d['duration_s'], (int, float)) \
            or abs(d['duration_s'] - duration) > 1.5:
        fail(f'the record declares duration_s '
             f'{d["duration_s"]} but the file measures '
             f'{duration:.2f}s')
    if not isinstance(d['frames'], int) \
            or abs(d['frames'] - duration * fps) > fps:
        fail(f'the record declares {d["frames"]} frames '
             f'but the measured duration and rate give '
             f'~{round(duration * fps)}')
    excerpts = d['excerpts']
    ep = d['episode_duration_s']
    if len(excerpts) != 3 or not isinstance(ep,
                                            (int, float)):
        fail('the record must declare exactly three '
             'excerpt windows and the episode duration')
    else:
        windows = []
        for ex in excerpts:
            if not isinstance(ex, dict) \
                    or not isinstance(ex.get('start_s'),
                                      (int, float)) \
                    or not isinstance(ex.get('end_s'),
                                      (int, float)):
                windows = None
                break
            windows.append((ex['start_s'], ex['end_s']))
        if windows is None:
            fail('an excerpt window carries no numeric '
                 'start_s/end_s')
        else:
            # On the manifest path the excerpt lengths are
            # judged against compute_windows by
            # _d12_manifest_errors (the declared excerpts
            # must equal the manifest's windows, and those
            # must recompute from the recorded cues); the
            # flat 20-second demand here would refuse the
            # builder's cue-snapped middle window a second
            # time (E15: 28.71 s — 2026-12-06). Off the
            # manifest path the record's excerpts are a
            # hand declaration and the 20-second rule
            # stands as written.
            manifest_binds = _sample_manifest_binds(
                entry, ep_num=ep_num)
            for i, (start, end) in enumerate(windows):
                if not manifest_binds \
                        and abs((end - start)
                                - D12_EXCERPT_S) > 0.6:
                    fail(f'excerpt {i + 1} spans '
                         f'{end - start:.2f}s, not a '
                         f'20-second sample')
            if abs(windows[0][0]) > 0.6:
                fail('the first excerpt does not start '
                     'at the beginning of the episode')
            if abs(windows[-1][1] - ep) > 0.6:
                fail('the last excerpt does not end at '
                     'the end of the episode')
            mid = ep / 2
            if not (windows[1][0] - 0.6 <= mid
                    <= windows[1][1] + 0.6):
                fail('the middle excerpt does not cover '
                     'the middle of the episode')
    if _sample_manifest_binds(entry, ep_num=ep_num):
        errors.extend(_d12_manifest_errors(entry, base, d))
    return errors


def _d12_manifest_errors(entry, base, deliverable):
    """D12 completion-manifest consumption (programme
    item (e)): for entries in the manifest era the seal
    consumes the sample build's ONE completion manifest —
    the same published set the review consumed — instead
    of trusting the record's declaration alone. The
    deliverable block names the manifest by SHA-256; the
    gate finds it in the packet by hash, re-derives the
    windows from the cue spans the manifest records (the
    shared sample_windows implementation — the seal
    recomputes, it does not re-declare), and binds the
    manifest's measured output to the samples file the
    record names. A missing binding, manifest or field
    is BLOCKED; a disagreement is a FAIL."""
    W = _sample_windows()
    P = "stage 'scene_sample' D12"
    cm = deliverable.get('completion_manifest')
    if not isinstance(cm, dict) \
            or not isinstance(cm.get('sha256'), str):
        return [P + ' is BLOCKED: the scene-sample '
                'record\'s deliverable block does not name '
                'the sample build\'s completion manifest '
                '(completion_manifest {file, sha256}) — '
                'entries dated on or after '
                + SAMPLE_MANIFEST_FROM + ' seal against '
                'the manifest the build published, not a '
                'hand declaration (docs/STAGE_RULES.md, '
                'D12)']
    path = _find_packet_file_by_hash(base, cm['sha256'])
    if path is None:
        return [P + ' is BLOCKED: the completion manifest '
                'the record names by SHA-256 is not present '
                'in the packet — the sample set cannot be '
                'consumed (docs/STAGE_RULES.md, D12)']
    try:
        manifest = json.loads(path.read_text(
            encoding='utf-8'))
    except (OSError, ValueError):
        manifest = None
    if not isinstance(manifest, dict) \
            or manifest.get('schema') != W.MANIFEST_SCHEMA:
        return [P + ': the completion manifest at '
                + str(path) + ' is not a readable '
                'samples-completion-manifest — the sample '
                'set cannot be consumed (docs/STAGE_RULES.md, '
                'D12)']
    errors = []

    def fail(msg):
        errors.append(P + ': ' + msg
                      + ' (docs/STAGE_RULES.md, D12)')

    out = (manifest.get('outputs') or {}).get('samples') \
        or {}
    if out.get('sha256') != deliverable.get('sha256'):
        fail('the completion manifest\'s measured samples '
             'SHA-256 does not match the deliverable block '
             '— the record must declare the exact file the '
             'build published')
    m_ep = manifest.get('episode_duration_s')
    d_ep = deliverable.get('episode_duration_s')
    if not isinstance(m_ep, (int, float)) \
            or not isinstance(d_ep, (int, float)) \
            or abs(m_ep - d_ep) > W.TOLERANCE_S:
        fail('the completion manifest\'s episode duration '
             'does not match the deliverable block')
        return errors
    cues = (manifest.get('inputs') or {}).get('cues') or {}
    spans = cues.get('spans')
    if not isinstance(spans, list) or not spans:
        fail('the completion manifest records no cue '
             'spans — the windows cannot be recomputed')
        return errors
    for err in W.validate_windows(
            manifest.get('windows'), m_ep, spans=spans):
        fail('completion manifest: ' + err)
    declared = deliverable.get('excerpts') or []
    built = manifest.get('windows') or []
    if len(declared) != len(built):
        fail('the record declares a different number of '
             'excerpt windows than the completion manifest '
             'carries')
    else:
        for i, (dec, got) in enumerate(zip(declared, built)):
            if not isinstance(dec, dict) \
                    or abs(dec.get('start_s', -1)
                           - got.get('start_s', -2)) \
                    > W.TOLERANCE_S \
                    or abs(dec.get('end_s', -1)
                           - got.get('end_s', -2)) \
                    > W.TOLERANCE_S:
                fail(f'the record\'s excerpt {i + 1} does '
                     'not match the completion manifest\'s '
                     'window — the deliverable block is '
                     'generated from the manifest, not '
                     'declared beside it')
    # The manifest's cues must be the packet's cues: when
    # the bound preflight record carries its cues hash,
    # the manifest's recorded cues hash must equal it.
    pf_rec, _pf_err = _bound_preflight(
        entry, base, 'D12', 'no preflight binding')
    if isinstance(pf_rec, dict) \
            and isinstance(pf_rec.get('cues_sha256'), str) \
            and cues.get('sha256') != pf_rec['cues_sha256']:
        fail('the completion manifest\'s cues SHA-256 '
             'does not match the cues the bound preflight '
             'record measured — the windows were computed '
             'from different cues than the packet sealed')
    return errors


def _d15_machine_errors(entry, base=None, record_path=None):
    """D15 as a machine rule (owner ruling, 2026-11-24; W2).

    For governed scene_sample entries the asset mix is read
    from the preflight record bound the same way as D6 (see
    _bound_preflight): the record carries ``asset_mix`` with
    ``text_flat_pct`` — the share of runtime a pool text page
    spends as flat backing under a non-DocPage template
    (tools/asset_mix.py). A missing binding or a missing mix
    is BLOCKED — fail closed. text_flat_pct over the 40% cap
    fails unless a valid exceptions-register row waives D15
    for this episode (see _d15_waiver_errors) — the era-bound
    story path. Grandfathered entries return [] here: D15
    does not apply to them at all.
    """
    if not _is_governed(entry):
        return []
    preflight, errors = _bound_preflight(
        entry, base, 'D15',
        'the stage entry binds no preflight '
        'record, so no asset mix exists to read — D15 is a '
        'machine rule from 2026-11-24 and cannot be attested '
        '(docs/STAGE_RULES.md, D15)')
    if errors:
        return errors
    mix = preflight.get('asset_mix')
    flat = mix.get('text_flat_pct') if isinstance(mix, dict) else None
    if not isinstance(flat, (int, float)) or isinstance(flat, bool):
        return ["stage 'scene_sample' D15 is BLOCKED: "
                'the bound preflight record carries no asset_mix '
                'text_flat_pct — the mix verdict cannot be read '
                '(docs/STAGE_RULES.md, D15)']
    # v2.9 (item 12; harvest-7 audit-2 F2/F3): the stored
    # number used to be read with NO trust binding at all —
    # a fabricated record (asset_mix 5.0 on a text-flat
    # episode) passed while D6 blocked the same entry. The
    # mix is RE-DERIVED from the record's bound shotlist +
    # pool (resolved by hash in the packet, like D6's
    # inputs); unresolvable inputs are BLOCKED, a derived
    # value that disagrees with the stored one is a FAIL,
    # and the cap is judged on the DERIVED value.
    sl_sha = preflight.get('shotlist_sha256')
    pool_sha = preflight.get('pool_sha256')
    sl_file = _find_packet_file_by_hash(base, sl_sha) \
        if isinstance(sl_sha, str) else None
    pool_file = _find_packet_file_by_hash(base, pool_sha) \
        if isinstance(pool_sha, str) else None
    if sl_file is None or pool_file is None:
        return ["stage 'scene_sample' D15 is BLOCKED: "
                "the bound preflight record's declared inputs "
                '(shotlist / pool) cannot be resolved in the '
                'packet by hash — the asset mix cannot be '
                're-derived (v2.9, harvest-7 audit-2 F2/F3)']
    try:
        sys.path.insert(0, str(_frozen_tools_dir()))
        import asset_mix as _am
        derived = _am.compute_mix(
            json.loads(sl_file.read_text(encoding='utf-8')),
            json.loads(pool_file.read_text(encoding='utf-8')))
        dflat = (derived.get('asset_mix') or {}).get(
            'text_flat_pct')
    except Exception as exc:  # fail closed, named
        return ["stage 'scene_sample' D15 is BLOCKED: "
                'asset-mix re-derivation could not run ('
                + type(exc).__name__ + ': ' + str(exc)[:120]
                + ') (v2.9, harvest-7 audit-2 F2)']
    if not isinstance(dflat, (int, float)) \
            or isinstance(dflat, bool):
        return ["stage 'scene_sample' D15 is BLOCKED: "
                'asset-mix re-derivation produced no '
                'text_flat_pct (v2.9, harvest-7 audit-2 F2)']
    if abs(float(dflat) - float(flat)) > 0.011:
        return ["stage 'scene_sample' D15: the bound "
                'preflight asset_mix text_flat_pct '
                + str(flat) + ' disagrees with the value '
                're-derived from the bound shotlist + pool ('
                + str(dflat) + ') — the stored mix is not '
                'evidence (v2.9, harvest-7 audit-2 F2)']
    flat = float(dflat)
    if flat <= D15_FLAT_CAP_PCT:
        return []
    waiver = _d15_waiver_errors(entry, record_path=record_path)
    if not waiver:
        return []
    return ["stage 'scene_sample' D15: text-page flat backing is "
            + ('%g' % flat) + '% of runtime in the bound preflight '
            'asset_mix, over the 40% cap, and no valid '
            'exceptions-register row waives D15 for this episode: '
            + '; '.join(waiver) + ' (docs/STAGE_RULES.md, D15)']


def _preflight_kind(preflight):
    """The DERIVED kind of a bound gate record (v2.11, Class
    A1, item 12): 'samples' for a samples-package record,
    'full' for a record carrying the preflight structure, and
    'unknown' for anything else. The declared kind is never
    trusted on its own — a samples record is recognised by
    its samples-package kind field, a preflight record by
    the structure only still_preflight writes."""
    if not isinstance(preflight, dict):
        return 'unknown'
    # H11 (Batch 15): the samples kind derives from the
    # record's verified STRUCTURE — the packager's
    # derived_kind witness or its five-hash envelope —
    # never from the declared `kind` field alone: a
    # samples record with `kind` deleted still derives
    # 'samples' and is refused at a full_render seal.
    if preflight.get('kind') == 'samples-package' \
            or preflight.get('derived_kind') == 'SAMPLES':
        return 'samples'
    _env = ('shotlist_sha256', 'pool_sha256', 'cues_sha256',
            'manifest_sha256', 'pack_sha256')
    if sum(1 for k in _env
           if isinstance(preflight.get(k), str)) >= 4 \
            and 'preflight_record' in preflight:
        return 'samples'
    if isinstance(preflight.get('window_gates'), dict) \
            or isinstance(preflight.get('shotlist_sha256'), str):
        return 'full'
    return 'unknown'


def _packet_file_by_self_hash(base, want):
    """The packet file whose parsed record_sha256 equals
    `want` (the preflight record's self-hash), or None. The
    search is by content, never by name (the C-RT04 pattern);
    files too large to be a gate record are skipped."""
    if base is None or not isinstance(want, str):
        return None
    try:
        candidates = sorted(p for p in Path(base).rglob('*')
                            if p.is_file())
    except OSError:
        return None
    for p in candidates:
        try:
            if p.stat().st_size > 8 * 1024 * 1024:
                continue
            data = json.loads(p.read_text(encoding='utf-8'),
                              object_pairs_hook=_no_dup_keys)
        except (OSError, ValueError):
            continue
        if isinstance(data, dict) \
                and data.get('record_sha256') == want \
                and _preflight_self_hash_ok(data):
            # H11 (Batch 15): the declared self-hash is
            # RECOMPUTED — a packet file whose content was
            # edited under its recorded record_sha256 is
            # not a match, however it is labelled.
            return data
    return None


def _f9_determinism_errors(entry, base, ep_num=None):
    """The determinism gate (programme item (g), lib-2.17;
    rule F9).

    A full_render entry dated on or after
    DETERMINISM_GATE_FROM stands only when the render record
    it binds (the entry's artifact) carries a
    determinism_check / spot-check gate outcome of PASS with
    at least one probe compared — the join ran the normalised
    spot-check against the preflight key stills and every
    probe matched. An entry whose date cannot be parsed
    cannot prove it predates the gate, so the gate applies
    (fail closed); an unreadable artifact or a missing
    outcome is BLOCKED, never a silent pass (absence is
    never a pass). Programme item (k): from
    DETERMINISM_GATE_FROM_EPISODE the episode key decides
    whenever the record carries an episode identity."""
    if base is None:
        return []
    entry_date = _applicability_date(entry)
    if not _era_reached(entry_date, DETERMINISM_GATE_FROM,
                        ep_num, DETERMINISM_GATE_FROM_EPISODE,
                        none=True):
        return []
    P = "stage 'full_render'"
    data = None
    rel = entry.get('artifact')
    if isinstance(rel, str):
        try:
            data = json.loads(
                _artifact_path(base, rel).read_text(
                    encoding='utf-8'))
        except (OSError, ValueError):
            data = None
    if not isinstance(data, dict):
        return [P + ' is BLOCKED: the determinism gate (F9) '
                'cannot read the render record bound as the '
                'stage artifact — the spot-check outcome '
                'cannot be verified (docs/STAGE_RULES.md, F9)']
    det = None
    outcomes = data.get('gate_outcomes')
    if isinstance(outcomes, list):
        for o in outcomes:
            if isinstance(o, dict) \
                    and o.get('gate') == 'determinism_check' \
                    and o.get('check_id') == 'spot-check':
                det = o
    if det is None:
        return [P + ' is BLOCKED: the render record carries '
                'no determinism_check spot-check outcome — '
                'for entries from ' + DETERMINISM_GATE_FROM +
                ' the normalised spot-check must run at the '
                'join and be recorded (docs/STAGE_RULES.md, F9)']
    if det.get('outcome') != 'PASS':
        return [P + ': the determinism spot-check outcome is '
                + repr(det.get('outcome')) + ', not PASS — a '
                'determinism failure at the join blocks the '
                'stage record like any other gate failure '
                '(docs/STAGE_RULES.md, F9)']
    compared = det.get('probes_compared')
    if not isinstance(compared, int) \
            or isinstance(compared, bool) or compared < 1:
        return [P + ': the determinism spot-check outcome '
                'records no compared probes — a PASS that '
                'compared nothing is not evidence '
                '(docs/STAGE_RULES.md, F9)']
    return []


def _full_render_preflight_errors(record, entry, base):
    """The governed full_render preflight binding, DERIVED
    (v2.11, Class A1, item 12). Until this batch nothing at
    the full_render seal required a preflight binding at
    all — E10's sealed entry carries `preflight = null` and
    verified clean. The binding now resolves, in order:
    (1) the entry's `preflight` {artifact, sha256};
    (2) an artifact-internal `preflight_record` / `preflight`
    binding (the _bound_preflight fallback pattern);
    (3) the artifact's `inputs.preflight_record_sha256` —
    the packet file carrying that record self-hash (E10's
    shipped shape: its full-render record names the
    preflight record's self-hash, so the binding derives
    with no sealed-record edit). Missing or unresolvable →
    refuse; a bound record whose DERIVED kind is samples →
    refuse; the narration re-derivation (A1b) runs on the
    resolved record exactly as at scene_sample."""
    if not _is_governed(entry) or base is None:
        return []
    P = "stage 'full_render'"
    artifact_data = None
    rel = entry.get('artifact')
    if isinstance(rel, str):
        try:
            artifact_data = json.loads(
                _artifact_path(base, rel).read_text(
                    encoding='utf-8'))
        except (OSError, ValueError):
            artifact_data = None
    binding = entry.get('preflight')
    if not isinstance(binding, dict) \
            and isinstance(artifact_data, dict):
        for key in ('preflight_record', 'preflight'):
            if isinstance(artifact_data.get(key), dict):
                binding = artifact_data[key]
                break
    preflight = None
    if isinstance(binding, dict):
        ref = (binding.get('artifact') or binding.get('file')
               or binding.get('ref'))
        want = binding.get('sha256')
        resolved = _resolve_triage(base, ref) \
            if isinstance(ref, str) else None
        if resolved is None or not isinstance(want, str):
            return [P + ': the bound preflight record does '
                    'not resolve to an existing packet file '
                    'with a recorded hash (v2.11, Class A1, '
                    'item 12)']
        if _digest(resolved.read_bytes()) != want:
            return [P + ': the preflight record at ' + ref
                    + ' has changed since it was bound '
                    '(SHA-256 mismatch) (v2.11, Class A1, '
                    'item 12)']
        try:
            preflight = json.loads(
                resolved.read_text(encoding='utf-8'),
                object_pairs_hook=_no_dup_keys)
        except ValueError:
            return [P + ': the bound preflight record at '
                    + ref + ' is not readable JSON (v2.11, '
                    'Class A1, item 12)']
    elif isinstance(artifact_data, dict):
        inputs = artifact_data.get('inputs')
        named = inputs.get('preflight_record_sha256') \
            if isinstance(inputs, dict) else None
        if isinstance(named, str):
            preflight = _packet_file_by_self_hash(base, named)
            if preflight is None:
                return [P + ': the full-render artifact names '
                        'preflight_record_sha256 '
                        + named[:12] + '… but no packet file '
                        'carries that record self-hash — the '
                        'binding does not derive (v2.11, '
                        'Class A1, item 12)']
    if preflight is None:
        return [P + ' is BLOCKED: a governed full_render '
                'entry must bind its preflight record '
                'derivably — on the entry, inside the '
                'artifact, or by the artifact\'s '
                'inputs.preflight_record_sha256 — and none '
                'of the three derivations resolves (v2.11, '
                'Class A1, item 12)']
    kind = _preflight_kind(preflight)
    if kind == 'samples':
        return [P + ': the bound gate record derives as a '
                'samples record — a samples-kind record '
                'bound at a full_render seal is refused '
                '(v2.11, Class A1, item 12)']
    if kind != 'full':
        return [_check_runner().incomplete_marker(
            P + ': the bound gate record\'s kind could not '
            'be derived — it carries neither the preflight '
            'structure nor a samples kind (v2.11, Class A1, '
            'item 12)')]
    verdict = _narration_verdict(
        preflight, _locked_narration_sha(record, base))
    if verdict == 'unbound':
        return [P + ' is BLOCKED: the bound preflight '
                'record is receipt-era (by its content) but '
                'carries no narration_sha256 — the narration '
                'its samples were gated on is unbound '
                '(v2.11, Class A1, item 11)']
    if verdict == 'mismatch':
        return [P + ': the preflight record\'s '
                'narration_sha256 does not match the locked '
                'narration recomputed at seal time '
                '(v2.11, Class A1, item 11)']
    # Verification round 2, item 10: from episode 15 the
    # seal requires the audio-denylist scan's verdict
    # over the packet's audio, read from the bound
    # preflight record's layers. Until this round nothing
    # at the seal read that layer at all — E14's record
    # reports NO_AUDIO and sealed clean. A FAIL refuses
    # outright; NO_AUDIO or a missing layer is
    # INCOMPLETE (absence is never a pass), never a
    # silent skip. E14 and earlier are grandfathered by
    # the era key.
    ep_num = _record_episode_number(record)
    # Round 6 (re-attack A classes 3+4): the requirement
    # keys on the era helper, not on the slug alone.
    # The (k) re-keying left this site reading
    # `ep_num is not None and ep_num >= 15` — a record
    # named 'ep15-bank-holiday' or 'e15_bank_holiday'
    # (no e(\d+) match) skipped the audio requirement
    # entirely while a proper 'e15-' record was held to
    # it. Through _era_reached the episode number
    # decides whenever the record carries one; an
    # identity-less record falls back to its entry
    # date (a current-era production is dated in the
    # era whatever its directory is named), and an
    # undatable one takes the strict polarity. Every
    # real E11–E14 record parses and predates the era,
    # so no sealed verdict changes.
    # Round 8 (re-attack 4, D-NEW2): the identity-less
    # fallback keys on the entry's APPLICABILITY date,
    # not its declared date. A governed entry's
    # applicability is its first seal, so a declared
    # date backdated one day inside BACKFILL_TOLERANCE
    # no longer switches the mandate off; an
    # ungoverned (grandfathered) entry's applicability
    # IS its declared date, so legacy practice is
    # unchanged.
    if _era_reached(_applicability_date(entry),
                    AUDIO_SEAL_FROM, ep_num,
                    AUDIO_SEAL_FROM_EPISODE, none=True):
        layers = preflight.get('layers')
        audio_state = layers.get('audio_denylist') \
            if isinstance(layers, dict) else None
        if audio_state == 'FAIL':
            return [P + ': the bound preflight record\'s '
                    'audio-denylist layer reports FAIL — '
                    'a banned audio form is among the '
                    'episode\'s audio assets (verification '
                    'round 2, item 10)']
        if audio_state != 'PASS':
            return [_check_runner().incomplete_marker(
                P + ': from episode '
                + str(AUDIO_SEAL_FROM_EPISODE) + ' the '
                'full_render seal requires the '
                'audio-denylist scan\'s PASS verdict over '
                'the packet\'s audio — the bound '
                'preflight record\'s audio layer reports '
                + repr(audio_state) + ', not PASS '
                '(verification round 2, item 10)')]
    return []


def _markerless_governed(record, entry=None):
    """H10: a record without the stage-rules marker is
    governed-era when any of its stage entries is dated
    on/after GOVERNANCE_CUTOFF — the record's own date
    evidence, not the marker, decides. The shipped
    markerless records (E3/E4/E5) all predate the cutoff
    and keep their recorded behaviour."""
    entries = record.get('stages', {})
    if not isinstance(entries, dict):
        return False
    cutoff = _parse_date(GOVERNANCE_CUTOFF)
    values = list(entries.values())
    if isinstance(entry, dict):
        values.append(entry)
    for e in values:
        if not isinstance(e, dict):
            continue
        d = _parse_date(e.get('date'))
        if d is not None and cutoff is not None \
                and d >= cutoff:
            return True
    return False


def _record_commit(repo_root, record_path):
    """HARDENING fixes 14/15 — the git commit the record
    was sealed under: the last commit that touched the
    episode record file. The seal resolves the checker
    and the roster FROM this commit, not from current
    disk state, so a checker or roster edited after the
    seal cannot retro-bless (or retro-condemn) a release.
    None when the record is not in a git worktree (the
    callers then fall back to disk state, the fix-3/5
    behaviour — the non-git path)."""
    if record_path is None:
        return None
    try:
        rel = Path(record_path).resolve().relative_to(
            Path(repo_root).resolve()).as_posix()
        r = subprocess.run(
            ['git', '-C', str(repo_root), 'log', '-1',
             '--format=%H', '--', rel],
            capture_output=True, text=True, timeout=30)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
    except (OSError, ValueError, subprocess.SubprocessError):
        pass
    return None


def _git_blob(repo_root, commit, rel):
    """The bytes of ``rel`` at ``commit``, or None."""
    if commit is None:
        return None
    try:
        r = subprocess.run(
            ['git', '-C', str(repo_root), 'show',
             f'{commit}:{rel}'],
            capture_output=True, timeout=30)
        if r.returncode == 0:
            return r.stdout
    except (OSError, subprocess.SubprocessError):
        pass
    return None


def _tools_rel(name):
    """A frozen tool file's path relative to its repo
    root (the path its blob carries in git history)."""
    p = _frozen_tools_dir() / name
    return p.relative_to(p.parents[3]).as_posix()


def _class_binding_errors(run_doc, entry, release):
    """Programme item (b) — a release carrying a class_key
    claims membership of a gate_outcomes class; the claim
    stands only when the record's own class table
    (``gate_outcome_classes``, written by the apply tool
    at landing) holds the class, the class's hash
    recomputes from the release's own defining fields,
    and the table entry names this check and this
    release's register id. A class_key with no matching
    table entry — or a hash that does not recompute — is
    a release wearing a class it does not belong to."""
    adj = _adjudication()
    P = "stage 'full_render'"
    name = str(entry.get('gate')) + ':' \
        + str(entry.get('check_id'))
    errors = []
    ckey = release.get('class_key')
    covers = release.get('class_covers')
    if not isinstance(covers, list) \
            or entry.get('check_id') not in covers:
        errors.append(
            P + ': released entry ' + name + ' carries '
            'class_key ' + str(ckey) + ' but its '
            'class_covers does not name this check — the '
            'class membership is not bound (programme '
            'item (b))')
    if release.get('class_sha256') != adj.class_sha256(
            release):
        errors.append(
            P + ': released entry ' + name + ': the '
            'class hash does not recompute from the '
            'release\'s own class fields — the class '
            'definition was edited after landing '
            '(programme item (b))')
    table = run_doc.get('gate_outcome_classes')
    match = None
    if isinstance(table, list):
        for row in table:
            if isinstance(row, dict) \
                    and row.get('class_key') == ckey:
                match = row
                break
    if match is None:
        errors.append(
            P + ': released entry ' + name + ' carries '
            'class_key ' + str(ckey) + ' but the record '
            'holds no gate_outcome_classes entry for it — '
            'the class is not the source of this release '
            '(programme item (b))')
    else:
        if match.get('class_sha256') \
                != release.get('class_sha256'):
            errors.append(
                P + ': released entry ' + name + ': the '
                'record\'s class entry hash differs from '
                'the release\'s class hash (programme '
                'item (b))')
        if match.get('gate') != release.get('gate') \
                or match.get('metric') \
                != adj.metric_of(entry.get('check_id')):
            errors.append(
                P + ': released entry ' + name + ': the '
                'record\'s class entry names a different '
                'gate/metric than this release (programme '
                'item (b))')
        if entry.get('check_id') not in (
                match.get('covers') or []):
            errors.append(
                P + ': released entry ' + name + ' is not '
                'in its class\'s recorded cover set '
                '(programme item (b))')
        if release.get('register_id') not in (
                match.get('register_ids') or []):
            errors.append(
                P + ': released entry ' + name + ': its '
                'register_id is not among the class\'s '
                'recorded register ids (programme item '
                '(b))')
        if match.get('root_cause') \
                != release.get('root_cause'):
            errors.append(
                P + ': released entry ' + name + ': the '
                'record\'s class entry states a different '
                'root cause than the release (programme '
                'item (b))')
    return errors


def _released_outcome_errors(run_doc, base, want, entry,
                               record_path, run_sha256=None):
    """The named-FAIL adjudication validation (v2.12
    item 6 remainder; شورا synthesis item 6).

    A run-record entry whose outcome is
    ``released_by_ruling`` is not a PASS and not a
    blocking outcome — it is a claim, and every part of
    the claim is verified here, at seal time, against
    the live files:

    * the original FAIL stays visible
      (``original_outcome`` == 'FAIL'; the detail line is
      the recorder's own and is never rewritten);
    * the bound release object names THIS entry's check
      (releasing X must not release Y) and validates
      through the shared adjudication module against
      the deliverable hash this record seals — checker
      version binding, shot, root cause, complete
      sign-off (every seated voice + the owner), and
      the apply-time bindings (register id, and the
      checker-defect ticket for a controlled metric);
    * every bound evidence / regression file is present
      in the packet BY HASH;
    * the register row the release auto-entered stands
      for this record, this stage and the entry's date
      (_applicable_rows, the one authority);
    * a bound checker-defect ticket resolves by hash to
      the ticket it names;
    * and no checker-defect ticket from ANOTHER episode
      is still open — adjudicating a controlled check
      owes its fix before the next episode seals
      (synthesis item 6). This episode's own open ticket
      does not block its own seal.

    HARDENING (2026-12-03, red-team constructions 1–5;
    adjudication.py carries the shared rules): the seal
    additionally re-reads the canonical checker file and
    compares its hash with the release's binding (fix 3);
    refuses evidence naming the film or the run record
    by hash and requires a checker-produced evidence
    artifact (fix 4); verifies the regression case as a
    named repo test (fix 4); checks the register row's
    owner against the council roster (fix 5); recomputes
    the FAIL detail's hash (fix 10); requires a non-open
    ticket to carry a hash-linked fix binding (fix 7);
    and treats a legacy ADJUDICATED entry as a claim of
    exactly the same kind — it stands only with a bound
    release passing this same validation, otherwise it
    blocks (fix 8; the legacy check_render
    --adjudications outcome no longer seals on its own).
    """
    errors = []
    adj = _adjudication()
    P = "stage 'full_render'"
    entry_date = _applicability_date(entry)
    this_relpath = _record_relpath(record_path)
    repo_root = _register_path().resolve().parents[1]
    # HARDENING fixes 14/15 — the checker hash and the
    # council roster are resolved from the record's git
    # commit when history exists: the release must bind
    # the checker AS OF the seal, judged by the roster AS
    # OF the seal — current disk state is the fallback
    # only where no git history resolves.
    commit = _record_commit(repo_root, record_path)
    commit_checker_sha = None
    commit_roster = None
    if commit is not None:
        blob = _git_blob(repo_root, commit,
                         _tools_rel('check_render.py'))
        if blob is not None:
            commit_checker_sha = _digest(blob)
        rblob = _git_blob(repo_root, commit,
                          _tools_rel('council_roster.json'))
        if rblob is not None:
            try:
                rdoc = json.loads(rblob)
                if isinstance(rdoc.get('seats'), list) \
                        and rdoc.get('owner'):
                    commit_roster = {
                        'seats': list(rdoc['seats']),
                        'owner': rdoc['owner']}
            except ValueError:
                commit_roster = None
    for e in run_doc.get('gate_outcomes', []):
        if not isinstance(e, dict) \
                or e.get('outcome') not in (
                    adj.RELEASED_OUTCOME, 'ADJUDICATED'):
            continue
        if e.get('outcome') == 'ADJUDICATED' \
                and not isinstance(e.get('release'), dict):
            errors.append(
                P + ': the entry ' + str(e.get('gate'))
                + ':' + str(e.get('check_id'))
                + ' carries the legacy ADJUDICATED outcome '
                'with no bound release — an ADJUDICATED '
                'entry stands only with a release that '
                'passes the hardened adjudication '
                'validation (v2.12 item 6 hardening, fix 8)')
            continue
        name = str(e.get('gate')) + ':' + str(e.get('check_id'))
        if e.get('original_outcome') != 'FAIL':
            errors.append(
                P + ': the released entry ' + name
                + ' does not preserve its original FAIL '
                '(original_outcome) — a release that hides '
                'the FAIL does not stand (v2.12 item 6)')
            continue
        release = e.get('release')
        if not isinstance(release, dict):
            errors.append(
                P + ': the released entry ' + name
                + ' carries no release object — an outcome '
                'of released_by_ruling without the bound '
                'ruling is not a release (v2.12 item 6)')
            continue
        if release.get('gate') != e.get('gate') \
                or release.get('check_id') != e.get('check_id'):
            errors.append(
                P + ': the release bound into entry ' + name
                + ' names a different check ('
                + str(release.get('gate')) + ':'
                + str(release.get('check_id'))
                + ') — releasing X must not release Y '
                '(v2.12 item 6)')
            continue
        for problem in adj.validate_release(
                release, film_sha256=want,
                require_bindings=True,
                roster=commit_roster):
            errors.append(P + ': released entry ' + name
                          + ': ' + problem
                          + ' (v2.12 item 6)')
        # Programme item (b) — a class-carrying release
        # must match the record's own class table.
        if release.get('class_key') is not None:
            errors.extend(_class_binding_errors(
                run_doc, e, release))
        # HARDENING fix 10 — the detail hash recomputed
        # from THIS entry: a detail edited after the
        # release (the record re-signed over it) breaks.
        if adj.detail_hash(e.get('detail')) \
                != release.get('detail_sha256'):
            errors.append(
                P + ': released entry ' + name
                + ' — the entry\'s detail does not hash '
                'to the release\'s detail_sha256; the '
                'words the ruling released are not the '
                'words in the record (v2.12 item 6 '
                'hardening, fix 10)')
        # HARDENING fixes 3/14 — the checker hash is
        # never trusted from the release alone: it must
        # equal the canonical checker's blob at the
        # record's commit (fix 14), or, where no git
        # history resolves, the canonical file as it
        # stands now (fix 3).
        checker_binding = release.get('checker')
        if isinstance(checker_binding, dict) \
                and e.get('gate') in adj.GATE_CHECKER:
            canon_sha = commit_checker_sha
            if canon_sha is None:
                canon = _frozen_tools_dir() \
                    / adj.GATE_CHECKER[e.get('gate')]
                try:
                    canon_sha = _digest(canon.read_bytes())
                except OSError:
                    canon_sha = None
            if canon_sha is None \
                    or checker_binding.get('sha256') \
                    != canon_sha:
                errors.append(
                    P + ': released entry ' + name
                    + ' — its checker binding does not '
                    'match the canonical checker as of '
                    'the record\'s commit (v2.12 item 6 '
                    'hardening, fixes 3/14)')
        # HARDENING fix 4 — evidence: present by hash,
        # never the film or the run record itself, and at
        # least one file the hash finds must be a
        # checker-produced artifact for the shot.
        found_checker_artifact = False
        if isinstance(release.get('evidence'), list):
            for b in release['evidence']:
                sha = b.get('sha256') \
                    if isinstance(b, dict) else None
                if not isinstance(sha, str):
                    continue
                if sha == want or (run_sha256 is not None
                                   and sha == run_sha256):
                    errors.append(
                        P + ': released entry ' + name
                        + ' binds the film or the run '
                        'record itself as evidence — a '
                        'check\'s evidence is the '
                        'checker\'s own artifacts (v2.12 '
                        'item 6 hardening, fix 4)')
                    continue
                found = _find_packet_file_by_hash(base, sha)
                if found is None:
                    errors.append(
                        P + ': released entry ' + name
                        + ' binds a file (sha256 '
                        + sha[:12]
                        + '…) that is not present in the '
                        'packet by hash (v2.12 item 6)')
                elif adj.is_checker_artifact_name(
                        found.name,
                        release.get('shot_id')):
                    found_checker_artifact = True
        if isinstance(release.get('evidence'), list) \
                and release['evidence'] \
                and not found_checker_artifact:
            errors.append(
                P + ': released entry ' + name
                + ' — no evidence file in the packet is '
                'a checker-produced artifact for this '
                'check (v2.12 item 6 hardening, fix 4)')
        # HARDENING fix 4 — the regression case verified
        # as a named test in the repo's suite.
        for problem in adj.verify_regression_case(
                release, repo_root):
            errors.append(P + ': released entry ' + name
                          + ': ' + problem
                          + ' (v2.12 item 6 hardening, fix 4)')
        rid = release.get('register_id')
        if isinstance(rid, str) and rid:
            _row, problems, reg_errors = _applicable_rows(
                rid, name, record_path, 'full_render',
                entry_date)
            for problem in reg_errors:
                errors.append(P + ': ' + problem)
            if problems:
                errors.append(
                    P + ': released entry ' + name
                    + ' — its exceptions-register row '
                    + rid + ' does not stand for this '
                    'record (' + ', '.join(problems)
                    + ') (v2.12 item 6)')
            # HARDENING fixes 5/15 — the row's owner is
            # the council roster's owner seat, the roster
            # read as of the record's commit when history
            # resolves.
            roster_owner = commit_roster['owner'] \
                if commit_roster else adj.roster_owner()
            if _row is not None \
                    and _row.get('owner') != roster_owner:
                errors.append(
                    P + ': released entry ' + name
                    + ' — its exceptions-register row '
                    + rid + ' names owner '
                    + repr(_row.get('owner'))
                    + ', not the council roster\'s owner '
                    'seat (v2.12 item 6 hardening, fix 5)')
        ticket = release.get('checker_defect_ticket')
        if isinstance(ticket, dict):
            root = _register_path().resolve().parents[1]
            tdoc = None
            try:
                raw = (root / str(
                    ticket.get('artifact', ''))).read_bytes()
                if _digest(raw) == ticket.get('sha256'):
                    tdoc = json.loads(raw)
            except (OSError, ValueError):
                tdoc = None
            if not isinstance(tdoc, dict) \
                    or tdoc.get('id') != ticket.get('id') \
                    or tdoc.get('check') != name:
                errors.append(
                    P + ': released entry ' + name
                    + ' — its checker-defect ticket binding '
                    'does not resolve to the ticket it '
                    'names (v2.12 item 6)')
    ticket_dir = (_register_path().resolve().parent
                  / 'ledger' / 'checker-defects')
    if ticket_dir.is_dir():
        for tpath in sorted(ticket_dir.glob('*.json')):
            try:
                tdoc = json.loads(tpath.read_bytes())
            except (OSError, ValueError):
                errors.append(
                    P + ': the checker-defect ticket '
                    + tpath.name + ' is unreadable — an '
                    'unverifiable ticket cannot prove its '
                    'fix landed (v2.12 item 6)')
                continue
            if isinstance(tdoc, dict) \
                    and tdoc.get('status') == 'open' \
                    and tdoc.get('episode_record') \
                    != this_relpath:
                errors.append(
                    P + ': checker-defect ticket '
                    + str(tdoc.get('id')) + ' ('
                    + str(tdoc.get('check'))
                    + ', opened for '
                    + str(tdoc.get('episode_record'))
                    + ') is still open — its fix must land '
                    'before the next episode seals '
                    '(v2.12 item 6)')
            elif isinstance(tdoc, dict) \
                    and tdoc.get('status') != 'open':
                # HARDENING fixes 7/16 — a non-open ticket
                # must PROVE its fix, and the proof is a
                # named regression test in the suite: a
                # bare status flip (construction 4b) or a
                # binding to an unrelated file/commit
                # closes nothing. CI running the suite
                # green is the test's execution proof.
                fix_problems = adj.verify_ticket_fix(
                    tdoc, repo_root)
                if fix_problems:
                    errors.append(
                        P + ': checker-defect ticket '
                        + str(tdoc.get('id'))
                        + ' is marked '
                        + repr(tdoc.get('status'))
                        + ' but its closure does not stand '
                        '(' + '; '.join(fix_problems)
                        + ') — a status flip without a '
                        'named regression test closes '
                        'nothing (v2.12 item 6 hardening, '
                        'fixes 7/16)')
    return errors


def _final_gates_binding_errors(entry, base, record_path=None,
                               already_sealed=False):
    """The final_gates verdict binding for full_render
    entries (Batch 15, item A; Batch 16, Class S:
    verify-a A3, verify-c C10, verify-d D1).

    Batch 15 read the verdict from a TYPED final_gates
    section inside the full-render record itself
    ({verdict: PASS, file_sha256}) — a claim the record
    made about a gate that may never have run, gated
    by a seal date the same file's author could
    backdate. Both freedoms are removed:

    * The verdict is read ONLY from the machine run
      record (render_chunks' record, gate_outcomes
      entry final_gates:final) that the full-render
      record binds by {artifact, sha256}. That entry
      carries the gate's outcome as a structured
      field, the file hash the gate itself printed,
      and the spec hash — the seal compares fields,
      never prose. A typed final_gates section in the
      record binds NOTHING by itself.
    * Applicability is the seal date on/after
      FINAL_GATES_FROM OR the record's own era
      content (a STRUCTURED final_gates section, a
      run_record binding, or a format_library
      naming v2.11+): a backdated seal cannot shed
      a binding its own content claims. Earlier
      entries with no era content (E10's shape,
      sealed 2026-11-26, format_library v2.10) are
      untouched, and so is a PROSE final_gates
      string — the v2.3-era record form (E8's
      shipped doc), from before any run record
      existed to bind.

    Batch 17 (B17-1) adds, in order: the run record's
    HMAC signature is verified FIRST (شورا Q1: the
    signature attests authorship by a key holder; an
    absent key, an absent signature, or a mismatch is
    a refusal with no unkeyed fallback); the record
    must carry the recorder's structure
    (_run_record_errors); the gate_outcomes must be
    COMPLETE for sealing — exactly one final_gates:
    final entry and no sibling outcome in a blocking
    state (an omitted or failed sibling gate cannot
    hide behind the one PASS); the deliverable hash
    must be a real hash naming a file present in the
    packet; the entry's spec_sha256 must EQUAL the
    in-force spec's hash (a value compare, not the
    Batch 16 presence check — deleting the field, or
    a gate run against an edited spec, refuses); and
    when the entry binds the preflight record the
    render consumed (preflight_sha256, Hark seed
    r3v), that record's own declared FAIL verdicts
    refuse the seal."""
    if not isinstance(entry, dict) or base is None:
        return []
    sealed = entry.get('sealed_on')
    seal_date = None
    if isinstance(sealed, str) and sealed.strip():
        try:
            seal_date = datetime.fromisoformat(
                sealed.replace('Z', '+00:00')).date()
        except ValueError:
            seal_date = _parse_date(sealed[:10])
    if seal_date is None:
        seal_date = _parse_date(entry.get('date'))
    P = "stage 'full_render'"
    rel = entry.get('artifact')
    doc = None
    if isinstance(rel, str):
        try:
            doc = json.loads(_artifact_path(
                base, rel).read_text(encoding='utf-8'))
        except (OSError, ValueError):
            doc = None
    if not isinstance(doc, dict):
        if seal_date is not None and seal_date >= \
                _parse_date(FINAL_GATES_FROM):
            return [P + ': the bound full-render record '
                    'is not readable, so no final_gates '
                    'verdict can bind to it (v2.11 '
                    'Batch 15, item A)']
        return []
    # Era content means content of the era that HAS
    # the machine run record: a run_record key, a
    # format_library naming v2.11+, or a STRUCTURED
    # final_gates section (the Batch 13-15 typed
    # form). A final_gates PROSE STRING is the
    # v2.3-era record form (E8's shipped doc carries
    # one) — that era had no run record to bind, and
    # its records are judged under their own era's
    # practice like every pre-machine record.
    era_content = (isinstance(doc.get('final_gates'),
                              dict)
                   or 'run_record' in doc)
    if not era_content:
        lib = doc.get('format_library')
        if isinstance(lib, str):
            # Batch 17 (B17-11; Hark S-F4): the version
            # claim is read case-insensitively and with
            # the 'v' optional — "V2.11" and a bare
            # "2.11" claim the same era "v2.11" does, and
            # the old lowercase-v-only pattern let both
            # spellings shed the binding.
            m = re.search(r'[vV]?(\d+)\.(\d+)', lib)
            if m and (int(m.group(1)), int(m.group(2))) \
                    >= (2, 11):
                era_content = True
    if not era_content and (seal_date is None
                            or seal_date < _parse_date(
                                FINAL_GATES_FROM)):
        return []
    deliverable = doc.get('deliverable')
    want = deliverable.get('sha256') \
        if isinstance(deliverable, dict) else None
    if not isinstance(want, str):
        box = doc.get('box_master')
        want = box.get('sha256') \
            if isinstance(box, dict) else None
    if not isinstance(want, str):
        return [P + ': the bound full-render record '
                'names no deliverable hash (deliverable '
                'or box_master), so no final_gates '
                'verdict can bind to it (v2.11 Batch 16, '
                'Class S)']
    binding = doc.get('run_record')
    if not isinstance(binding, dict) \
            or not isinstance(binding.get('artifact'), str) \
            or not isinstance(binding.get('sha256'), str):
        return [P + ': the bound full-render record '
                'binds no machine run record '
                '(run_record: {artifact, sha256}) — the '
                'final_gates verdict is read from the '
                'run record render_chunks wrote, never '
                'from a verdict typed into this record '
                '(v2.11 Batch 16, Class S, A3/C10/D1)']
    run_doc = None
    try:
        run_path = _artifact_path(base,
                                  binding['artifact'])
        run_raw = run_path.read_bytes()
        if _digest(run_raw) == binding['sha256']:
            run_doc = json.loads(run_raw)
    except (OSError, ValueError):
        run_doc = None
    if not isinstance(run_doc, dict):
        return [P + ': the bound run record ('
                + binding['artifact'] + ') is missing, '
                'unreadable, or does not hash to the '
                'bound sha256 — the final_gates verdict '
                'cannot bind (v2.11 Batch 16, Class S)']
    # Batch 17 (B17-1e): the signature is verified
    # FIRST, before any content is read from the record.
    # The signature attests authorship only; the content
    # checks below still judge what the record says.
    ok, why = _seal_key().verify_record(run_doc)
    if not ok:
        return [P + ': the bound run record fails seal '
                'signature verification — ' + str(why)
                + ' (v2.11 Batch 17, B17-1)']
    shape_errors = _run_record_errors(run_doc)
    if shape_errors:
        return [P + ': ' + e for e in shape_errors]
    matches = [e for e in run_doc.get('gate_outcomes', [])
               if isinstance(e, dict)
               and e.get('gate') == 'final_gates'
               and e.get('check_id') == 'final_gates:final']
    if len(matches) != 1:
        return [P + ': the bound run record carries '
                + str(len(matches)) + ' final_gates:final '
                'outcome entries, not exactly one — the '
                'verdict cannot bind (v2.11 Batch 16, '
                'Class S)']
    fg = matches[0]
    # Batch 17 (B17-1b): completeness — no sibling gate
    # outcome may sit in a blocking state behind the one
    # PASS. The mandatory set beyond final_gates:final
    # is invocation-dependent in the recorder's design
    # (check_render runs only with segments, the clean
    # comparison only when due), so completeness is
    # exactly-one-final plus no non-PASS sibling; a
    # sibling the recorder ran and reported FAIL /
    # BLOCKED / ERROR / INCOMPLETE / NOT_RUN refuses.
    blocking = [e for e in run_doc['gate_outcomes']
                if e is not fg
                and e.get('outcome')
                in _RUN_BLOCKING_OUTCOMES]
    if blocking:
        named = ', '.join(
            str(e.get('gate')) + ':' + str(e.get('check_id'))
            + '=' + str(e.get('outcome')) for e in blocking)
        return [P + ': the bound run record carries '
                'non-PASS gate outcomes beside the '
                'final_gates PASS (' + named + ') — the '
                'run the verdict travels with is not clean '
                '(v2.11 Batch 17, B17-1)']
    if fg.get('outcome') != 'PASS':
        return [P + ': the run record\'s final_gates '
                'outcome is ' + repr(fg.get('outcome'))
                + ', not PASS — the deliverable gate\'s '
                'verdict travels with the seal (v2.11 '
                'Batch 15, item A)']
    # Batch 17 (B17-1c): the deliverable hash must be a
    # real hash naming a file present in the packet —
    # the Batch 16 code compared two strings a single
    # hand could type consistently (Hark S-F5 /
    # DuckA-F5's empty-string shape included).
    if not re.fullmatch(r'[0-9a-f]{64}', want) \
            or _find_packet_file_by_hash(base, want) \
            is None:
        return [P + ': the deliverable hash this record '
                'names (' + want[:12] + '…) is not a '
                'SHA-256 naming a file present in the '
                'packet — the verdict binds a deliverable '
                'that must exist (v2.11 Batch 17, B17-1)']
    if fg.get('file_sha256') != want:
        return [P + ': the run record\'s final_gates '
                'PASS is for file hash '
                + str(fg.get('file_sha256'))[:12] + '…, '
                'not the deliverable this record names ('
                + want[:12] + '…) — the verdict must bind '
                'the exact final.mp4 (v2.11 Batch 16, '
                'Class S)']
    # Batch 17 (B17-1c; Hark S-F6): the spec binding is
    # a VALUE compare against the in-force spec — the
    # Batch 16 presence check let any non-empty string
    # (and a deleted field beside an edited spec) pass.
    in_force_spec = _in_force_spec_sha256()
    if already_sealed:
        # Already-sealed entry (verification round-2
        # Batch 1): the spec identity bound at seal
        # time stands; a later spec edit does not
        # retro-block the sealed full_render. The
        # binding must still be a real hash — absence
        # is not excused.
        spec_ok = isinstance(fg.get('spec_sha256'), str) \
            and re.fullmatch(r'[0-9a-f]{64}',
                             fg['spec_sha256']) is not None
    else:
        spec_ok = in_force_spec is not None \
            and fg.get('spec_sha256') == in_force_spec
    if not spec_ok:
        return [P + ': the run record\'s final_gates '
                'entry names spec_sha256 '
                + str(fg.get('spec_sha256'))[:12] + '…, '
                'not the in-force deliverable spec ('
                + str(in_force_spec)[:12] + '…) — the gate '
                'must have judged against the spec in '
                'force (v2.11 Batch 17, B17-1)']
    # HARDENING fix 9 (red-team construction 2): the seal
    # requires that check_render RAN — a check_render gate
    # entry must exist, and the driver-bound checker
    # identity entry (check_render:checker) must name the
    # canonical checker file's hash as it stands now and
    # the film hash this record seals. A record with no
    # check_render entry (a render invoked without
    # --shotlist/--manifest), or with stub-shaped PASS
    # entries and no identity binding, does not seal.
    cr_entries = [e for e in run_doc['gate_outcomes']
                  if isinstance(e, dict)
                  and e.get('gate') == 'check_render']
    if not cr_entries:
        return [P + ': the bound run record carries no '
                'check_render gate entry — a full_render '
                'seal requires check_render to have run '
                '(v2.12 item 6 hardening, fix 9)']
    identity = [e for e in cr_entries
                if e.get('check_id') == 'check_render:checker']
    if len(identity) != 1:
        return [P + ': the bound run record carries '
                + str(len(identity)) + ' check_render '
                'checker-identity entries, not exactly one '
                '— the checker that ran is not bound '
                '(v2.12 item 6 hardening, fix 9)']
    canon_checker_sha = None
    try:
        canon_checker_sha = _digest(
            (_frozen_tools_dir()
             / 'check_render.py').read_bytes())
    except OSError:
        canon_checker_sha = None
    if already_sealed:
        # Same already-sealed boundary for the checker
        # identity: bound at seal time, still required
        # to be a real hash, not re-judged against
        # check_render.py as edited since.
        checker_ok = isinstance(
            identity[0].get('checker_sha256'), str) \
            and re.fullmatch(
                r'[0-9a-f]{64}',
                identity[0]['checker_sha256']) is not None
    else:
        checker_ok = canon_checker_sha is not None \
            and identity[0].get('checker_sha256') \
            == canon_checker_sha
    if not checker_ok:
        return [P + ': the run record\'s checker-identity '
                'entry does not bind the canonical '
                'check_render.py as it stands now '
                '(v2.12 item 6 hardening, fix 9)']
    if identity[0].get('film_sha256') != want:
        return [P + ': the run record\'s checker-identity '
                'entry binds film hash '
                + str(identity[0].get('film_sha256'))[:12]
                + '…, not the deliverable this record '
                'names (' + want[:12] + '…) — check_render '
                'must have judged this film (v2.12 item 6 '
                'hardening, fix 9)']
    # HARDENING fix 12 — the band-off reference map is
    # hash-bound in the identity entry: the map the
    # checker consumed must be the map in the packet. A
    # swapped map (different bytes than the bound hash)
    # fails the by-hash lookup; and any highlight verdict
    # in the record requires a bound, resolvable map —
    # without one the verdict was judged against an
    # unverifiable reference.
    bo_sha = identity[0].get('band_off_sha256')
    has_highlight = any(
        isinstance(e, dict)
        and e.get('gate') == 'check_render'
        and isinstance(e.get('check_id'), str)
        and e['check_id'].rsplit(':', 1)[-1] == 'highlight'
        for e in run_doc['gate_outcomes'])
    if bo_sha is not None:
        if not isinstance(bo_sha, str) \
                or _find_packet_file_by_hash(base, bo_sha) \
                is None:
            return [P + ': the checker-identity entry '
                    'binds a band-off reference map ('
                    + str(bo_sha)[:12] + '…) that is not '
                    'present in the packet by hash — the '
                    'map the checker used is not the map '
                    'in the packet (v2.12 item 6 '
                    'hardening, fix 12)']
    elif has_highlight:
        return [P + ': the run record carries highlight '
                'verdicts but its checker-identity entry '
                'binds no band-off reference map — the '
                'highlight oracle\'s reference is '
                'unverifiable (v2.12 item 6 hardening, '
                'fix 12)']
    # Batch 17 (B17-1; Hark seed r3v): when the entry
    # binds the preflight record the render consumed,
    # that record's own declared FAIL verdicts refuse
    # the seal — the scene_sample stage may have judged
    # a different, passing record.
    pf_sha = fg.get('preflight_sha256')
    if isinstance(pf_sha, str) and pf_sha:
        pf_path = _find_packet_file_by_hash(base, pf_sha)
        pf_doc = None
        if pf_path is not None:
            try:
                pf_doc = json.loads(pf_path.read_bytes())
            except ValueError:
                pf_doc = None
        if not isinstance(pf_doc, dict):
            return [P + ': the run record\'s final_gates '
                    'entry binds a preflight record ('
                    + pf_sha[:12] + '…) that is not present '
                    'and readable in the packet (v2.11 '
                    'Batch 17, B17-1)']
        pf_problems = _bound_preflight_verdict_errors(
            pf_doc)
        if pf_problems:
            return [P + ': the preflight record the '
                    'render consumed reports failure ('
                    + '; '.join(pf_problems) + ') — a FAIL '
                    'preflight cannot underlie a sealed '
                    'render (v2.11 Batch 17, B17-1; Hark '
                    'seed r3v)']
    # v2.12 item 6 (remainder): entries released by
    # ruling are validated last, once the record they
    # travel with is itself proven — each release is
    # checked field by field against the packet, the
    # register and the ticket ledger.
    return _released_outcome_errors(
        run_doc, base, want, entry, record_path,
        run_sha256=binding['sha256'])


def _entry_already_sealed(record, stage, entry):
    """True when `entry` is exactly the entry already
    sealed inside `record` for `stage` and the record's
    own seal hash verifies (verification round-2
    Batch 1, 2026-12-11).

    This is the already-sealed boundary: a stage entry
    sealed under the gate code of its day must not be
    retro-blocked because gate code was edited after
    the seal (E18 scene_sample: word_sync_audit.py
    edited after sealing; E18 full_render:
    check_render.py likewise). Staleness of gate code /
    config / spec therefore does not invalidate an
    already-sealed entry. A NEW entry (record time, or
    any re-record whose entry differs from the sealed
    one) is not already sealed and faces the full
    current-code staleness checks; substance checks
    (verdicts, re-derivation, bindings, hashes) run
    either way."""
    if not isinstance(record, dict) \
            or not isinstance(entry, dict):
        return False
    stages = record.get('stages')
    if not isinstance(stages, dict) \
            or stages.get(stage) != entry:
        return False
    try:
        return record.get('state_sha256') == _seal(record)
    except (TypeError, ValueError):
        return False


def _attestation_coverage_errors(record, stage, entry,
                                 record_path=None,
                                 ep_num=None,
                                 d6_machine=False):
    """Attestation exact-coverage/shape + na bans for
    one stage entry — extracted verbatim from
    stage_rule_errors (2026-12-10) so the gating
    producer (stage.attestation_coverage) runs the
    SAME computation the seal runs, not a copy of
    its want-set logic. stage_rule_errors keeps the
    legacy/absent-entry exits; a direct caller must
    apply them itself (the producer reads a legacy
    or incomplete record INCOMPLETE, never PASS)."""
    errors = []
    full = list(ATTESTATION_RULES[stage])
    if stage == 'scene_sample' and not d6_machine:
        # Grandfathered entries keep D6 in the attestation set,
        # in its checklist position (after D5).
        full.insert(5, 'D6')
    if stage == 'scene_sample' \
            and not _d12_is_machine(entry, ep_num=ep_num):
        # Entries before the D12 measurement era keep D12
        # in the attestation set, in its checklist
        # position (last).
        full.append('D12')
    entry_date = _applicability_date(entry)
    converted = tuple(
        rule for rule in
        CONVERTED_ATTESTATION_RULES.get(stage, ())
        if ep_num is not None and ep_num >=
        converted_attestation_from_episode(stage, rule))
    # Batch 3: from E19 (identity-less: line-era
    # declared date, the line's fail-closed era)
    # line-covered AND advisory rules carry no
    # attestation — zero [attestation] blocking.
    declared = _parse_date(entry.get('date')) \
        if isinstance(entry, dict) else None
    batch3_era = (
        ep_num is not None and ep_num >=
        LINE_COVERED_ATTESTATION_FROM_EPISODE) or (
        ep_num is None and not (
            declared is not None and declared
            < _parse_date(LINE_CHECKLIST_FROM_DATE)))
    line_covered = LINE_COVERED_ATTESTATION_RULES.get(
        stage, ()) if batch3_era else ()
    advisory = ADVISORY_ATTESTATION_RULES.get(
        stage, ()) if batch3_era else ()
    want = [rule for rule in full
            if rule not in converted
            and rule not in line_covered
            and rule not in advisory
            and _rule_binds(stage, rule, entry_date, ep_num=ep_num)]
    got = entry.get('attestations')
    if not isinstance(got, list):
        if want or got is not None:
            errors.append(
                "stage '" + stage + "' must carry an attestations list covering " +
                ', '.join(want) + ' (docs/STAGE_RULES.md)')
    else:
        seen = []
        for item in got:
            if not isinstance(item, dict) or not isinstance(item.get('rule'), str):
                errors.append("stage '" + stage + "' has a malformed attestation entry: " +
                              json.dumps(item, ensure_ascii=False, sort_keys=True))
                continue
            rule = item['rule']
            seen.append(rule)
            if item.get('status') not in ('done', 'na', 'waived'):
                errors.append(
                    "stage '" + stage + "' attestation " + rule +
                    " must have status 'done', 'na' or 'waived'")
            elif item['status'] == 'na':
                reason = item.get('reason')
                if not isinstance(reason, str) or not reason.strip():
                    errors.append(
                        "stage '" + stage + "' attestation " + rule +
                        " is 'na' without a reason")
                if (rule in NA_FORBIDDEN_RULES
                        and _era_reached(
                            entry_date, NA_FORBIDDEN_FROM, ep_num,
                            NA_FORBIDDEN_FROM_EPISODE, none=False)):
                    errors.append(
                        "stage '" + stage + "' attestation " + rule +
                        " is 'na', but " + rule + ' states a count, a '
                        'duration or a measurement — it can only be done '
                        'or waived on a register row, never not-applicable '
                        '(docs/STAGE_RULES.md enforcement notes; audit '
                        '2026-11-22)')
                if _is_governed(entry):
                    # The na restriction (شورا decision, 2026-11-24).
                    if rule in NA_NEVER_RULES:
                        errors.append(
                            "stage '" + stage + "' attestation " + rule +
                            " is 'na', but " + rule + "'s subject cannot "
                            'be inapplicable — it can only be done, or '
                            'waived on a register row, never '
                            'not-applicable (docs/STAGE_RULES.md '
                            'enforcement notes; شورا decision, '
                            '2026-11-24)')
                    elif rule not in NA_FORBIDDEN_RULES:
                        errors.extend(_na_register_errors(
                            stage, rule, item, entry,
                            record_path=record_path))
            elif item['status'] == 'waived':
                errors.extend(_waiver_errors(stage, rule, item, entry,
                                             record_path=record_path))
        if d6_machine and 'D6' in seen:
            errors.append(
                "stage 'scene_sample' attestation D6 is not accepted "
                'on a governed entry: D6 is a machine rule from '
                '2026-11-24, read from the bound preflight '
                'window-gate results, not declared '
                '(docs/STAGE_RULES.md, D6)')
        for rule in converted:
            if rule in seen:
                errors.append(
                    "stage '" + stage + "' attestation " + rule
                    + ' is not accepted from episode '
                    + str(converted_attestation_from_episode(
                        stage, rule))
                    + ': ' + rule + ' is machine-enforced '
                    '(WS5 conversion, 2026-12-10), read from '
                    'the check, not declared '
                    '(docs/STAGE_RULES.md, ' + rule + ')')
        for rule in line_covered:
            if rule in seen:
                errors.append(
                    "stage '" + stage + "' attestation " + rule
                    + ' is not accepted from episode '
                    + str(LINE_COVERED_ATTESTATION_FROM_EPISODE)
                    + ': ' + rule + ' is covered by the '
                    'production line producer artifact '
                    '(Batch 3), read from its evidence, '
                    'not declared (docs/STAGE_RULES.md, '
                    + rule + ')')
        for rule in advisory:
            if rule in seen:
                errors.append(
                    "stage '" + stage + "' attestation " + rule
                    + ' is not accepted from episode '
                    + str(ADVISORY_ATTESTATION_FROM_EPISODE)
                    + ': ' + rule + ' is advisory from '
                    'episode 19 (Batch 3) — judgement '
                    'with no tool producer is an advisory '
                    'note, never a blocking attestation '
                    'tick (docs/STAGE_RULES.md, '
                    + rule + ')')
        unknown = [rule for rule in seen if rule not in full
                   and not (d6_machine and rule == 'D6')]
        if unknown or len(seen) != len(set(seen)) or \
                any(rule not in seen for rule in want):
            errors.append(
                "stage '" + stage + "' attestations must cover exactly " +
                ', '.join(want) + '; got ' +
                (', '.join(sorted(seen)) if seen else 'none'))
    return errors


def stage_rule_errors(record, stage, entry=None, base=None,
                      record_path=None):
    """Hard-rule violations of one stage entry (docs/STAGE_RULES.md).

    Returns a list of human-readable violations. Legacy records
    (no ``stage_rules`` marker) are grandfathered and always
    return []. An absent entry is the caller's existence check,
    not a rule violation, and also returns []. ``base`` (the
    record's directory) and ``record_path`` let the cold-review
    receipt and the waiver path match run against the real
    files. A direct caller without ``record_path`` skips the
    cold-review receipt's file resolution, but a WAIVER claim
    checked without the record's path fails closed — scoping
    is part of the claim, not an optional extra (v2.6,
    red-team C4).
    """
    if not rules_bound(record) \
            and not _markerless_governed(record, entry):
        # Hard legacy definition (owner decision, 2026-11-22):
        # grandfathering covers records created before LEGACY_CUTOFF.
        # A markerless record may present a waiver at all only when
        # every stage entry predates the cutoff; a newer record
        # cannot claim legacy to dodge the exceptions register.
        # Records that present no waiver verify exactly as before.
        # H10 (Batch 15): marker ABSENCE is not itself the
        # exemption — a markerless record whose own entry
        # dates reach the governance era (GOVERNANCE_CUTOFF)
        # was created under the current library and is
        # judged by current rules below; only genuinely
        # pre-governance markerless records take this exit.
        entries = record.get('stages', {})
        if isinstance(entries, dict) and any(
                _uses_waiver(e) for e in entries.values()):
            dates = [_parse_date(e.get('date')) for e in entries.values()
                     if isinstance(e, dict)]
            cutoff = _parse_date(LEGACY_CUTOFF)
            if (not dates or any(d is None for d in dates)
                    or any(d >= cutoff for d in dates)):
                return [
                    'the record presents a waived attestation without the '
                    'stage-rules marker and its entries do not all predate ' +
                    LEGACY_CUTOFF + '; a newer record cannot claim legacy — ' +
                    'the waiver must stand on a row of the exceptions ' +
                    'register (docs/STAGE_RULES.md)']
        return []
    if entry is None:
        entry = record.get('stages', {}).get(stage)
    if not entry:
        return []
    # Programme item (k): the one episode identity every
    # era decision below keys to when the record carries
    # it (None for the pre-system and fragment records,
    # whose eras keep the date key — see _era_reached).
    ep_num = _record_episode_number(record)
    # FLIP (owner ruling 2026-12-10): from episode 18
    # D15/F8/V1/F9 are advisory — measured and reported
    # by their producers, never stage-blocking errors.
    # D12/D16/F7 stay deciding inside the six categories.
    flip_era = ep_num is not None and ep_num >= 18
    errors = []
    # Production line (owner order, 2026-12-10): every
    # stage's checklist ticked with evidence, era-gated
    # inside; runs on record, verify and previous-stage
    # paths alike, so an unticked stage blocks the next.
    errors.extend(_line_checklist_errors(
        stage, entry, base=base, record_path=record_path,
        ep_num=ep_num, record=record))
    errors.extend(_backfill_errors(stage, entry, record_path=record_path))
    app_date = _applicability_date(entry)
    if stage == 'voice' and not flip_era and _machine_rule_binds(
            'voice', 'V1', app_date, ep_num=ep_num):
        checks = entry.get('checks')
        if not isinstance(checks, dict):
            checks = {}
        count = checks.get('synthesis_requests')
        single_take = _era_reached(
            app_date, SINGLE_TAKE_FROM, ep_num,
            SINGLE_TAKE_FROM_EPISODE, none=False)
        if not isinstance(count, int) or isinstance(count, bool):
            errors.append(
                "stage '" + stage + "' must carry checks.synthesis_requests "
                "(the audio plan's planned main-take count) in its record entry [K06]")
        elif single_take and count != 1:
            errors.append(
                "stage '" + stage + "' synthesis_requests is " + str(count) +
                '; from ' + SINGLE_TAKE_FROM + ' the single-take rule '
                'allows exactly 1 planned main synthesis request [K06]')
        elif count < 0 or count > MAX_SYNTHESIS_REQUESTS:
            errors.append(
                "stage '" + stage + "' synthesis_requests is " + str(count) +
                '; the cap is at most ' + str(MAX_SYNTHESIS_REQUESTS) + ' [K06]')
        repairs = checks.get('repair_requests')
        if not isinstance(repairs, int) or isinstance(repairs, bool):
            errors.append(
                "stage '" + stage + "' must carry checks.repair_requests "
                '(the proven-defect repair-generation count, 0 when none) '
                'in its record entry [K06]')
        elif repairs < 0:
            errors.append(
                "stage '" + stage + "' repair_requests is " + str(repairs) +
                '; it cannot be negative [K06]')
        elif repairs > 0:
            log = checks.get('repair_log')
            if not _repair_log_reference(log):
                errors.append(
                    "stage '" + stage + "' carries repair_requests > 0 but no "
                    'checks.repair_log reference to the repair log (the voice '
                    'record file logging each repair with its defect proof '
                    'and post-repair verification) [K06]')
    if stage == 'voice':
        errors.extend(_tts_journal_errors(
            entry, base, record=record, record_path=record_path))
        errors.extend(_alignment_binding_errors(
            record, entry, base, record_path=record_path))
        errors.extend(_repair_log_errors(
            entry, base, record, record_path))
    if stage in COLD_REVIEW_STAGES:
        errors.extend(_cold_review_errors(stage, entry, base=base,
                                          ep_num=ep_num))
    if stage == 'topic':
        # Verifier item 4: dated autocomplete + Trends +
        # outlier artifacts (or a T6 register waiver) from
        # DEMAND_EVIDENCE_FROM_EPISODE; era-gated inside.
        errors.extend(_demand_evidence_errors(
            entry, base=base, record_path=record_path,
            ep_num=ep_num))
    if stage == 'comparison':
        # Audit finding 1: typed transcript + comments
        # artifacts (or an M1 register waiver) from
        # AUDIT_SEAL_FROM_EPISODE; era-gated inside.
        errors.extend(_comparison_evidence_errors(
            entry, base=base, record_path=record_path,
            ep_num=ep_num))
    if stage == 'final_package':
        # Audit finding 5a: the F7 final cold-review
        # evidence binds the package seal from
        # AUDIT_SEAL_FROM_EPISODE; era-gated inside.
        errors.extend(_cold_review_errors(
            stage, entry, base=base, ep_num=ep_num,
            record=record))
    if stage in STILLS_REVIEW_STAGES and not (
            flip_era and stage == 'full_render'):
        # F8 advisory from episode 18 (flip); D14's
        # historical scene_sample window is untouched.
        errors.extend(_stills_review_errors(stage, entry, base=base,
                                            ep_num=ep_num))
    if stage == 'scene_sample':
        errors.extend(_factual_review_errors(
            record, entry, base=base))
    d6_machine = stage == 'scene_sample' and _is_governed(entry)
    if stage == 'scene_sample':
        # D6 machine enforcement also runs on the transition
        # path: _previous_stage_errors calls stage_rule_errors,
        # so a scene_sample whose hold verdict fails blocks the
        # full_render record exactly like D13/D14.
        errors.extend(_d6_machine_errors(
            entry, base=base,
            narration_sha256=_locked_narration_sha(record, base),
            record_path=record_path, episode=record.get('episode'),
            already_sealed=_entry_already_sealed(
                record, stage, entry)))
        # D15 machine enforcement runs on the same path, so an
        # over-cap mix blocks the full_render transition too.
        if not flip_era:
            errors.extend(_d15_machine_errors(
                entry, base=base, record_path=record_path))
        # D12 measurement (v2.12 item 6 remainder): for
        # entries in the measurement era the samples are
        # probed, not attested — the check self-gates on
        # the era predicate.
        errors.extend(_d12_machine_errors(entry, base=base,
                                          ep_num=ep_num))
    if stage == 'text_lock':
        # X8: claim verification completes BEFORE the
        # lock (E18 B-3); era-gated inside.
        errors.extend(_claim_verification_errors(
            entry, base=base, record_path=record_path,
            ep_num=ep_num))
    if stage == 'text_lock' and base is not None:
        # X5's mechanical half runs here (Batch 15: it used
        # to run only via a separate transition-path adapter
        # — deleted in Batch 17, B17-10c — so a direct
        # stage_rule_errors adjudication, the seal's own
        # surface, never saw it). _quote_errors gates itself
        # on the X7 era.
        errors.extend(_quote_errors(base, entry))
    if stage == 'full_render':
        # v2.11 (Class A1, item 12): the governed full_render
        # preflight binding is derived, never merely declared
        # — see _full_render_preflight_errors.
        errors.extend(_full_render_preflight_errors(
            record, entry, base))
        # Batch 15 (item A, R-B13-1): entries first sealed
        # under the v2.11 library also bind the
        # deliverable gate's verdict for the exact
        # deliverable hash — a final file without a
        # final_gates PASS for its own hash cannot seal
        # as full_render (and so cannot be made visible:
        # set-visibility verifies this same entry).
        errors.extend(_final_gates_binding_errors(
            entry, base, record_path=record_path,
            already_sealed=_entry_already_sealed(
                record, stage, entry)))
        # Programme item (g), lib-2.17: the determinism
        # gate (F9) — the join's normalised spot-check must
        # be recorded PASS in the render record for entries
        # of its era (see _f9_determinism_errors).
        if not flip_era:
            errors.extend(_f9_determinism_errors(
                entry, base, ep_num=ep_num))
    errors.extend(_attestation_coverage_errors(
        record, stage, entry,
        record_path=record_path, ep_num=ep_num,
        d6_machine=d6_machine))
    return errors


# Evidence-label binding (شورا decision, 2026-11-24; R5-#14,
# synthesis decision 7): a file bound under a named evidence
# role must carry that role's content — but ONLY for roles with
# a content schema. EVIDENCE_ROLE_SCHEMAS is the single named
# place carrying the schema'd-role list: adding an evidence
# role to production use REQUIRES an entry here (a schema is
# the minimal machine-checkable shape of the role's file).
# Roles not listed here are excluded from content validation
# explicitly — today every role in use (the three below, from
# the E7/E8 text_lock records) has a schema, so the exclusion
# set is empty; a future role without a schema must be named
# in this comment when it is introduced.
EVIDENCE_ROLE_SCHEMAS = {
    # The claim ledger is a CSV whose header names the claim
    # column (real ledgers: 'claim_id,...,claim,...').
    'claim_ledger': 'csv-claim-header',
    # The independent review sheet records per-item verdicts.
    'independent_review': 'text-with-verdicts',
    # The story-craft sheet records its eight items PASS/FAIL.
    'story_craft_sheet': 'text-with-verdicts',
    # The quotes plan is a JSON list of {text, source}
    # entries. Registered in v2.11 Class C: the role became
    # required text_lock data, and this registry's own rule
    # (above) requires a schema entry for a role in
    # production use — without one, every honest plan
    # binding recorded the F-18 INCOMPLETE.
    'quotes_plan': 'json-quote-plan',
    # The A4 proof's episode allowlist (JSON list or one
    # word per line). The role has been in production use
    # since v2.9 — _proof_errors reads it from the evidence
    # binding, and DECISIONS (item D1) models the quotes
    # plan on "the proof_allowlist pattern" — but the
    # Class C registration missed it, so under F-18 every
    # governed text_lock that bound its required allowlist
    # recorded INCOMPLETE while every one that omitted it
    # failed the A4 proof: the seal path was unsatisfiable.
    # Registered 2026-11-29 (post-freeze repair, E11 — the
    # first v2.11 text lock; see the batch-17 ledger note).
    'proof_allowlist': 'word-list',
}


def _evidence_content_errors(name, path):
    """Content-schema validation for one bound evidence file."""
    kind = EVIDENCE_ROLE_SCHEMAS.get(name)
    if kind is None:
        # v2.11 (Class M1, F-18): a bound evidence role with no
        # registered content schema means the content check
        # cannot run for this file — INCOMPLETE, not a silent
        # pass. (Roles are registered in EVIDENCE_ROLE_SCHEMAS;
        # an unknown role is a gap in the gate, not in the
        # episode.)
        return [_check_runner().incomplete_marker(
            "stage 'text_lock' evidence file '" + name + "' is "
            'bound under a role with no registered content '
            'schema, so its content could not be checked '
            '(v2.11, Class M1, F-18)')]
    try:
        text = path.read_text(encoding='utf-8', errors='replace')
    except OSError:
        # v2.11 (Class M1, F-19): the evidence file exists in
        # the binding but cannot be read here, so its content
        # check could not run — INCOMPLETE.
        return [_check_runner().incomplete_marker(
            "stage 'text_lock' evidence file '" + name + "' "
            'could not be read at ' + str(path) + ', so its '
            'content could not be checked (v2.11, Class M1, '
            'F-19)')]
    if kind == 'word-list':
        words = None
        try:
            parsed = json.loads(text)
            if isinstance(parsed, list) and parsed and all(
                    isinstance(x, str) and x.strip()
                    for x in parsed):
                words = parsed
        except ValueError:
            words = None
        if words is None:
            lines = [ln.strip() for ln in text.splitlines()
                     if ln.strip()]
            if lines and all(not re.search(r'\s', ln)
                             for ln in lines):
                words = lines
        if words is None:
            return ["stage 'text_lock' evidence file '" + name +
                    "' is bound as a proof allowlist but is not a "
                    'word list (a JSON list of words, or one word '
                    'per line) — a file bound under a role must '
                    "carry that role's content (R5-#14)"]
    elif kind == 'json-quote-plan':
        try:
            plan = json.loads(text)
        except ValueError:
            plan = None
        if not isinstance(plan, list) or any(
                not isinstance(q, dict)
                or not isinstance(q.get('text'), str)
                or not q['text'].strip() for q in plan):
            return ["stage 'text_lock' evidence file '" + name +
                    "' is bound as a quotes plan but is not a JSON "
                    'list of {text, source} entries with non-empty '
                    'text — a file bound under a role must carry '
                    "that role's content (R5-#14)"]
    elif kind == 'csv-claim-header':
        first = text.splitlines()[0].lower() if text.splitlines() else ''
        if 'claim' not in first:
            return ["stage 'text_lock' evidence file '" + name +
                    "' is bound as a claim ledger but its first line "
                    'is not a CSV header naming a claim column — a '
                    'file bound under a role must carry that '
                    "role's content (R5-#14)"]
    elif kind == 'text-with-verdicts':
        if not re.search(r'\bPASS\b|\bFAIL\b', text):
            return ["stage 'text_lock' evidence file '" + name +
                    "' is bound as a review/sheet role but holds no "
                    'PASS/FAIL verdicts — a file bound under a role '
                    'must carry that role\'s content (R5-#14)']
    return []


# v2.12 item 6 (Decision 1; شورا 2026-12-02): the coded
# relocation exception for voice bindings sealed with absolute
# paths. The register rule the exception stands on, and the
# first-seal boundary of its coverage: the _artifact_path root
# fix landed 2026-12-02, so 2026-12-03 is the first day a seal
# could only have been made by tooling that refuses absolute
# bindings — an entry first sealed on or after it gets no
# exception, ever.
RELOCATION_RULE = 'RELOCATION'
RELOCATION_SEALED_BEFORE = '2026-12-03'


def _relocation_artifact_matches(named, sealed):
    """Whether a register binding names the sealed artifact.

    Exact string equality, or the repository-relative form: a
    non-absolute `named` that is a whole path-component suffix
    of the sealed absolute string (verifier item 6 — the
    register carries repo-relative paths, never one machine's
    absolute paths). A bare filename suffix with a partial
    component never matches."""
    if not isinstance(named, str) or not named:
        return False
    if named == sealed:
        return True
    if Path(named).is_absolute() or '..' in Path(named).parts:
        return False
    return sealed.endswith('/' + named)


def _relocation_binding(record, entry, base, record_path,
                        field, binding):
    """The coded relocation exception for one voice binding
    (v2.12 item 6, Decision 1; the D15 pattern).

    Returns (row, path) when the binding may be resolved
    inside the packet despite its sealed absolute path, else
    None — the caller then reports the ordinary path error
    (fail closed). ALL of these must hold:

    - the sealed binding's artifact really is absolute, and
      the entry was first sealed before
      RELOCATION_SEALED_BEFORE (the root fix's landing);
    - the exceptions register holds a row with rule
      RELOCATION that _applicable_rows — the one applicability
      authority — judges applicable to THIS record at the
      voice stage on the entry's applicability date;
    - that row's `bindings` list names THIS field with the
      binding's sealed artifact — either the exact sealed
      string, or its repository-relative form (the register
      carries no machine absolute paths; a relative artifact
      matches only as a whole path-component suffix of the
      sealed absolute string) — and recorded SHA-256, and
      names a packet-relative replacement path;
    - the replacement resolves inside the packet (containment
      via _artifact_path), its bytes hash to the recorded
      SHA-256, and it is the very file _find_packet_file_by_hash
      locates by that hash — a filename alone is never trusted
      (C-RT04), and a symlink out of the packet never counts.

    The exception removes ONLY the path-escape error: the
    caller runs every normal check on the resolved file
    (hash, contents, self-consistency, linkage). A missing or
    altered file stays blocked, waiver in place or not.
    """
    if not isinstance(binding, dict) \
            or not isinstance(binding.get('artifact'), str) \
            or not Path(binding['artifact']).is_absolute() \
            or not isinstance(binding.get('sha256'), str):
        return None
    moment, _precise = _first_seal(entry)
    if moment is None \
            or moment.date() >= _parse_date(
                RELOCATION_SEALED_BEFORE):
        return None
    by_id, reg_errors = _load_register()
    if reg_errors or not by_id:
        return None
    on_date = _applicability_date(entry)
    for rid in sorted(by_id):
        row = by_id[rid]
        if row.get('rule') != RELOCATION_RULE:
            continue
        _row, problems, errors = _applicable_rows(
            rid, RELOCATION_RULE, record_path, 'voice', on_date)
        if errors or problems:
            continue
        bindings = row.get('bindings')
        if not isinstance(bindings, list):
            continue
        named = [item.get('field') for item in bindings
                 if isinstance(item, dict)
                 and isinstance(item.get('field'), str)]
        if len(set(named)) != len(named):
            # H1 (migration step 4): one field, one binding —
            # a row naming the same field twice is malformed
            # and confers no exception; the list is never
            # collapsed first-match-wins over contradictory
            # entries.
            continue
        for item in bindings:
            if not isinstance(item, dict) \
                    or item.get('field') != field \
                    or not _relocation_artifact_matches(
                        item.get('artifact'), binding['artifact']) \
                    or item.get('sha256') != binding['sha256'] \
                    or not isinstance(item.get('path'), str):
                continue
            try:
                path = _artifact_path(base, item['path'])
            except ValueError:
                continue
            if not path.is_file():
                continue
            if _digest(path.read_bytes()) != binding['sha256']:
                continue
            found = _find_packet_file_by_hash(base,
                                              binding['sha256'])
            if found is None \
                    or found.resolve() != path.resolve():
                continue
            return row, path
    return None


def public_waiver_notes(record, stage, base=None,
                        record_path=None):
    """The loud WAIVED lines for a stage whose verdict stands
    on a coded register exception (v2.12 item 6, Decision 1):
    a waived pass is VISIBLE, never folded into a plain pass.
    The CLI prints these after a successful check; the ledger
    self-check counts them separately. Re-derived from the
    register and the packet on every call — the same
    derivation the binding checks themselves run."""
    if stage not in ('voice', 'scene_sample') or base is None \
            or not isinstance(record, dict):
        return []
    entry = record.get('stages', {}).get(stage)
    if not isinstance(entry, dict):
        return []
    if stage == 'scene_sample':
        # W7 (v2.12 chart re-landing): the D6 receipt
        # staleness stands waived only when the register
        # verification re-proves it here, and the line
        # carries the underlying mismatch verbatim — the
        # receipt is stale, never fresh.
        preflight, _errs = _bound_preflight(
            entry, base, 'D6', 'no preflight binding')
        if _errs or not isinstance(preflight, dict):
            return []
        receipt = preflight.get('receipt')
        if not isinstance(receipt, dict):
            return []
        found = _d6_register_waiver(
            entry, receipt, record_path,
            episode=record.get('episode'))
        if found is None:
            return []
        row, _match = found
        bound = row['d6_staleness']
        return [
            'WAIVED ' + str(row.get('id')) + ": stage "
            "'scene_sample' D6 receipt staleness stands "
            'waived under exceptions register row '
            + str(row.get('id')) + ' (rule D6, expires '
            + str(row.get('expires')) + ') — hash staleness '
            'from a non-applicable additive admission '
            '(causing commits '
            + ', '.join(c[:12] + '…' for c in
                        bound['causing_commits'])
            + '); evidence bundle '
            + bound['evidence_bundle'] + ' verified against '
            'the register digest. The receipt is STALE, not '
            'fresh — the underlying mismatch stands as '
            'waived debt: gate code changed since the '
            'preflight ran (validate_shotlist.py, '
            'build_stills_pack.py, layout.mjs) — the '
            'receipt is stale; the gate config (limits.json) '
            'changed since the preflight ran — the receipt '
            'is stale (شورا ruling 2026-12-03, W7)']
    checks = entry.get('checks')
    if not isinstance(checks, dict):
        return []
    notes = []
    for field in ('tts_journal', 'narration_alignment'):
        binding = checks.get(field)
        found = _relocation_binding(record, entry, base,
                                    record_path, field, binding)
        if found is None:
            continue
        row, path = found
        notes.append(
            'WAIVED ' + str(row.get('id')) + ": stage 'voice' " +
            field + ' binding was sealed with an absolute path '
            'and is verified via exceptions register row ' +
            str(row.get('id')) + ' (rule ' + RELOCATION_RULE +
            '): relocated to ' +
            path.relative_to(Path(base).resolve()).as_posix() +
            ' inside the packet, matched by its recorded '
            'SHA-256, with all normal checks applied (v2.12 '
            'item 6, Decision 1)')
    return notes


def _tts_journal_errors(entry, base, record=None,
                        record_path=None):
    """V1 evidence binding (شورا decision, 2026-11-24).

    A governed voice entry binds the TTS adapter's
    machine-written journal in checks.tts_journal {artifact,
    sha256} (the _evidence_errors pattern), and the gate
    validates the journal's CONTENTS against the recorded
    counts. Journal format (from the voice tooling's real
    journals, E7/E8): one JSON object per line; a synthesis
    request is a line with an integer 'part' and a 'take'
    ('main' for a planned main take, 'r1', 'r2', … for a
    whole-piece repair regeneration) whose 'status' is 'OK'
    (the request completed and produced audio); adjudication
    lines (status ACCEPTED / DEFECTIVE-DISCARDED) are not
    requests. Completeness: the journal must show a completed
    main take for every part 1..synthesis_requests — a
    correctly-hashed but incomplete journal fails — and the
    completed repair takes must number exactly
    repair_requests (a recorded 0 means the journal shows 0).

    v2.12 item 6 (Decision 2): counting is at ROW level —
    exactly one completed 'main' row per part (the former
    set-collapse let two OK mains for one part verify against
    a claim of one). The take vocabulary is closed: 'main',
    'r<n>' / 'repair<n>' repairs, 'alias<n>' aliases (counted
    separately from repairs); any other take value is an
    error. A second DISPATCH of take 'main' for the same part
    is an error — a re-synthesis is a repair take; a DISPATCH
    row without OK is an attempt, not a synthesis, and counts
    as neither a main nor a repair.
    """
    if not _is_governed(entry):
        return []
    if base is None:
        # v2.11 (Class M1, F-21): a governed voice entry's
        # journal binding cannot be resolved without the
        # record's directory — the check could not run.
        return [_check_runner().incomplete_marker(
            "stage 'voice' TTS journal check could not run: "
            'no record directory was supplied to resolve the '
            'binding against (v2.11, Class M1, F-21)')]
    checks = entry.get('checks')
    if not isinstance(checks, dict):
        checks = {}
    binding = checks.get('tts_journal')
    if not isinstance(binding, dict) \
            or not isinstance(binding.get('artifact'), str) \
            or not isinstance(binding.get('sha256'), str):
        return ["stage 'voice' must bind the TTS journal in "
                'checks.tts_journal ({artifact, sha256}) — the '
                "counts stand on the adapter's machine-written "
                'journal, not on declaration (V1; شورا decision, '
                '2026-11-24)']
    try:
        path = _artifact_path(base, binding['artifact'])
    except ValueError:
        # v2.12 item 6 (Decision 1): the coded relocation
        # exception — a pre-fix seal whose register row covers
        # this exact binding resolves inside the packet by
        # hash; anything else keeps the ordinary escape error.
        relocated = _relocation_binding(
            record, entry, base, record_path, 'tts_journal',
            binding)
        if relocated is None:
            return ["stage 'voice' tts_journal path escapes the "
                    'record directory: ' + binding['artifact']]
        path = relocated[1]
    if not path.is_file():
        return ["stage 'voice' tts_journal is missing: " + str(path)]
    if _digest(path.read_bytes()) != binding['sha256']:
        return ["stage 'voice' tts_journal has changed since it "
                'was bound (SHA-256 mismatch): ' + str(path)]
    main_ok = {}
    repair_ok = 0
    alias_ok = 0
    main_dispatches = {}
    errors = []
    for lineno, line in enumerate(
            path.read_text(encoding='utf-8', errors='replace')
            .splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except ValueError:
            errors.append("stage 'voice' tts_journal line " +
                          str(lineno) + ' is not a JSON object — '
                          'the journal is machine-written and must '
                          'parse end to end (V1)')
            continue
        if not isinstance(row, dict) \
                or not isinstance(row.get('part'), int) \
                or isinstance(row.get('part'), bool) \
                or not isinstance(row.get('take'), str):
            errors.append("stage 'voice' tts_journal line " +
                          str(lineno) + ' is not a synthesis record '
                          "({'part', 'take', 'status', …}) — the "
                          'journal format is the one the voice '
                          'tooling writes (V1)')
            continue
        take = row['take']
        # v2.12 item 6 (Decision 2): the take vocabulary is
        # closed — 'main'; 'r<n>' / 'repair<n>' repair takes
        # (both legacy spellings kept); 'alias<n>' alias takes,
        # counted separately from repairs. Any other value is
        # an error: a typo no longer silently becomes a
        # "repair".
        if take == 'main':
            kind = 'main'
        elif re.fullmatch(r'(r|repair)\d+', take):
            kind = 'repair'
        elif re.fullmatch(r'alias\d+', take):
            kind = 'alias'
        else:
            errors.append(
                "stage 'voice' tts_journal line " + str(lineno) +
                ' names take ' + repr(take) + ', which is outside '
                "the closed take vocabulary ('main', 'r<n>' / "
                "'repair<n>', 'alias<n>') — a take outside the "
                'vocabulary cannot be counted (V1; v2.12 item 6, '
                'Decision 2)')
            continue
        # Seventh verdict J: a journal re-bound with
        # voice "Puck" passed because only hashes were
        # compared. Route fields, when the journal
        # carries them, must be the settled channel
        # route (Charon, gemini-*-tts, the settled
        # style); absent fields keep the sealed form.
        if row.get('voice') is not None \
                and row['voice'] != 'Charon':
            errors.append(
                "stage 'voice' tts_journal line "
                + str(lineno) + ' names voice '
                + repr(row['voice'])
                + ", not the settled channel voice "
                "'Charon' (V3)")
        if row.get('model') is not None and not re.fullmatch(
                r'gemini-[\w.-]+-tts', str(row['model'])):
            errors.append(
                "stage 'voice' tts_journal line "
                + str(lineno) + ' names model '
                + repr(row['model'])
                + ', not the Gemini TTS route (V3)')
        if row.get('style') is not None and row['style'] \
                != 'Investigative, conversational':
            errors.append(
                "stage 'voice' tts_journal line "
                + str(lineno) + ' names style '
                + repr(row['style'])
                + ', not the settled style (V3)')
        if row.get('status') == 'DISPATCH':
            # Attempt discipline (Decision 2): a DISPATCH row
            # without OK is an attempt, not a synthesis — it
            # counts as neither a main nor a repair. But a
            # part's planned main take is dispatched exactly
            # once: a re-synthesis is a repair take, never a
            # second main dispatch.
            if kind == 'main':
                main_dispatches[row['part']] = \
                    main_dispatches.get(row['part'], 0) + 1
            continue
        if row.get('status') != 'OK':
            continue
        if kind == 'main':
            main_ok[row['part']] = main_ok.get(row['part'], 0) + 1
        elif kind == 'repair':
            repair_ok += 1
        else:
            alias_ok += 1
    if errors:
        return errors
    for part in sorted(main_dispatches):
        if main_dispatches[part] > 1:
            errors.append(
                "stage 'voice' tts_journal dispatches take 'main' "
                'for part ' + str(part) + ' ' +
                str(main_dispatches[part]) + ' times — a planned '
                'main take is dispatched exactly once; a '
                're-synthesis is recorded as a repair take (V1; '
                'v2.12 item 6, Decision 2)')
    for part in sorted(main_ok):
        if main_ok[part] > 1:
            errors.append(
                "stage 'voice' tts_journal shows " +
                str(main_ok[part]) + " completed 'main' takes for "
                'part ' + str(part) + ' — exactly one completed '
                'main take per part stands; the count is at row '
                'level, never collapsed into a set (V1; v2.12 '
                'item 6, Decision 2)')
    mains = checks.get('synthesis_requests')
    repairs = checks.get('repair_requests')
    if isinstance(mains, int) and not isinstance(mains, bool):
        if sorted(main_ok) != list(range(1, mains + 1)):
            errors.append(
                "stage 'voice' tts_journal covers main takes for "
                'parts ' + (', '.join(str(p) for p in
                                       sorted(main_ok)) or 'none') +
                ' but checks.synthesis_requests claims ' +
                str(mains) + ' — the journal must cover every '
                'synthesized piece the counts claim (V1)')
    if isinstance(repairs, int) and not isinstance(repairs, bool):
        if repair_ok != repairs:
            errors.append(
                "stage 'voice' tts_journal shows " +
                str(repair_ok) + ' completed repair take(s) but '
                'checks.repair_requests records ' + str(repairs) +
                ' — a recorded count must mean the journal shows '
                'exactly that many (V1)')
    return errors


_ALIGNMENT_TOOL = None


def _alignment_tool():
    """The sealed narration alignment tool (v2.11, Class M3):
    loaded by file location from the frozen tools dir and
    cached — the _check_runner pattern. episode_state
    consumes the ONE module's artifact_problems; the
    artifact's internal-consistency contract (schema,
    self-hash, counts) is never copied here."""
    global _ALIGNMENT_TOOL
    if _ALIGNMENT_TOOL is None:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            'narration_alignment',
            _frozen_tools_dir() / 'narration_alignment.py')
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _ALIGNMENT_TOOL = mod
    return _ALIGNMENT_TOOL


# The Class F adoption date (a policy cutoff of the
# COLD_REVIEW_CUTOFF kind — a fact about when the pipeline
# began requiring the binding, not a release date): governed
# voice entries whose applicability date falls on or after
# it must bind the sealed narration alignment.
ALIGNMENT_FROM = '2026-11-26'
# Programme item (k): the episode key (E11's voice entry,
# applicability 2026-11-29, is the first the date binds;
# the earlier governed voice entries, E8–E10, predate it).
ALIGNMENT_FROM_EPISODE = 11


def _alignment_binding_errors(record, entry, base,
                              record_path=None):
    """Sealed-alignment binding (v2.11, Class F, Batch 8).

    Batch 5 built the sealed narration alignment artifact
    (narration-alignment/1: the locked narration aligned to
    the ASR stream, hash-chained to both) and its docstring
    named this binding as the Batch 8-F integration point:
    word_sync's cross-validation is only as strong as the
    seal standing behind the artifact it consumes. A
    governed voice entry binds the artifact in
    checks.narration_alignment ({artifact, sha256}) — the
    _evidence_errors pattern, like the V1 TTS journal — and
    the gate verifies:
      - the bound file's bytes hash to the recorded sha256;
      - the artifact is internally consistent (its own
        alignment_sha256 and counts, via the ONE alignment
        module's artifact_problems);
      - its narration_sha256 equals the digest of the
        record's text_lock narration, RECOMPUTED from the
        bound narration bytes (Batch 2's doctrine — the
        recorded text_lock sha256 is never trusted as the
        comparison value).
    The artifact's asr_sha256 linkage is enforced at
    consumption: word_sync refuses an audited stream whose
    hash differs from the alignment's.

    Applicability: the binding is REQUIRED for governed
    voice entries whose applicability date is on or after
    ALIGNMENT_FROM (an unparseable applicability date fails
    closed, the _rule_binds pattern). Earlier governed
    entries (E8–E10) sealed before the pipeline required
    the artifact and are not retro-failed; a binding that
    IS present is verified at any date. Non-governed
    entries are untouched.
    """
    if not _is_governed(entry):
        return []
    checks = entry.get('checks')
    if not isinstance(checks, dict):
        checks = {}
    binding = checks.get('narration_alignment')
    bound = isinstance(binding, dict) \
        and isinstance(binding.get('artifact'), str) \
        and isinstance(binding.get('sha256'), str)
    app = _applicability_date(entry)
    required = _era_reached(app, ALIGNMENT_FROM,
                            _record_episode_number(record),
                            ALIGNMENT_FROM_EPISODE, none=True)
    if not bound:
        if not required:
            return []
        return ["stage 'voice' must bind the sealed narration "
                'alignment in checks.narration_alignment '
                '({artifact, sha256}) — word_sync '
                'cross-validates against the alignment, so '
                'the seal stands behind the exact artifact '
                'it consumes (v2.11, Class F)']
    if base is None:
        # v2.11 (Class M1 pattern): the binding cannot be
        # resolved without the record's directory — the
        # check could not run.
        return [_check_runner().incomplete_marker(
            "stage 'voice' narration-alignment binding check "
            'could not run: no record directory was supplied '
            'to resolve the binding against (v2.11, '
            'Class F)')]
    try:
        path = _artifact_path(base, binding['artifact'])
    except ValueError:
        # v2.12 item 6 (Decision 1): the coded relocation
        # exception, exactly as in _tts_journal_errors.
        relocated = _relocation_binding(
            record, entry, base, record_path,
            'narration_alignment', binding)
        if relocated is None:
            return ["stage 'voice' narration_alignment path "
                    'escapes the record directory: '
                    + binding['artifact']]
        path = relocated[1]
    if not path.is_file():
        return ["stage 'voice' narration_alignment is "
                'missing: ' + str(path)]
    raw = path.read_bytes()
    if _digest(raw) != binding['sha256']:
        return ["stage 'voice' narration_alignment has "
                'changed since it was bound (SHA-256 '
                'mismatch): ' + str(path)]
    try:
        art = json.loads(raw.decode('utf-8'))
    except ValueError:
        return ["stage 'voice' narration_alignment is not "
                'readable JSON: ' + str(path)]
    problems = _alignment_tool().artifact_problems(art)
    if problems:
        return ["stage 'voice' narration_alignment is not "
                'an internally consistent '
                'narration-alignment/1 record: '
                + '; '.join(problems)]
    locked = _locked_narration_sha(record, base)
    if locked is None:
        return [_check_runner().incomplete_marker(
            "stage 'voice' narration-alignment narration "
            'linkage could not be checked: the record\'s '
            'text_lock narration bytes are unavailable to '
            'recompute their digest (v2.11, Class F)')]
    if art.get('narration_sha256') != locked:
        return ["stage 'voice' narration_alignment binds "
                'narration sha256 '
                + str(art.get('narration_sha256'))
                + ' but the record\'s text_lock narration '
                'recomputes to ' + locked + ' — the alignment '
                'was sealed against another narration cut '
                '(v2.11, Class F)']
    return []


def _repair_log_reference(log):
    """Whether checks.repair_log stands as a repair-log
    reference at all: a non-empty file reference (the sealed
    shape before v2.12 item 6) or a {artifact, sha256} binding
    dict (the shape Decision 3 requires of new seals). The
    era shape itself is _repair_log_errors' business."""
    if isinstance(log, str):
        return bool(log.strip())
    if isinstance(log, dict):
        return isinstance(log.get('artifact'), str) \
            and bool(log.get('artifact')) \
            and isinstance(log.get('sha256'), str) \
            and bool(log.get('sha256'))
    return False


# v2.12 item 6 (Decision 3): entries first sealed on or after
# this date must HASH-BIND their repair log. The date is the
# landing of the change itself (2026-12-02 commits; 2026-12-03
# is the first day a seal could only have been made under it)
# — the same boundary discipline as RELOCATION_SEALED_BEFORE.
# Entries sealed before it keep their sealed shape and are
# verified by the compatible narrative path instead; no sealed
# record is rewritten.
REPAIR_LOG_BINDING_FROM = '2026-12-03'


_REPAIR_SECTION_RE = re.compile(r'^(#{1,6})\s*Repair\s+(\d+)\b',
                                re.M)
_HEADING_RE = re.compile(r'^(#{1,6})\s', re.M)


def _repair_sections(text):
    """The 'Repair N' sections of a repair log: {N: body}.

    A section runs from its heading to the next heading of
    the same or higher level, or to the end of the text."""
    sections = {}
    for m in _REPAIR_SECTION_RE.finditer(text):
        level = len(m.group(1))
        start = m.end()
        end = len(text)
        for hm in _HEADING_RE.finditer(text, start):
            if len(hm.group(1)) <= level:
                end = hm.start()
                break
        sections[int(m.group(2))] = text[start:end]
    return sections


def _repair_block_present(body, marker, until=None):
    """Whether a section body carries a non-empty block under
    `marker` (the '**Defect proof.**' / '**Post-repair
    verification.**' lead-ins of the voice record format):
    the marker must appear, and real text must follow it
    (up to the `until` marker, when given)."""
    i = body.find(marker)
    if i < 0:
        return False
    rest = body[i + len(marker):]
    if until is not None:
        j = rest.find(until)
        if j >= 0:
            rest = rest[:j]
    return bool(rest.strip(' \t\r\n.*#'))


def _journal_rows(entry, base, record, record_path):
    """The bound TTS journal's rows, or None when the journal
    cannot be resolved and verified here (in which case
    _tts_journal_errors already reports why — this reader
    never duplicates its verdicts)."""
    checks = entry.get('checks')
    if not isinstance(checks, dict):
        return None
    binding = checks.get('tts_journal')
    if not isinstance(binding, dict) \
            or not isinstance(binding.get('artifact'), str) \
            or not isinstance(binding.get('sha256'), str):
        return None
    try:
        path = _artifact_path(base, binding['artifact'])
    except ValueError:
        relocated = _relocation_binding(
            record, entry, base, record_path, 'tts_journal',
            binding)
        if relocated is None:
            return None
        path = relocated[1]
    if not path.is_file() \
            or _digest(path.read_bytes()) != binding['sha256']:
        return None
    rows = []
    for line in path.read_text(encoding='utf-8',
                               errors='replace').splitlines():
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except ValueError:
            return None
        if isinstance(row, dict):
            rows.append(row)
    return rows


def _repair_log_errors(entry, base, record, record_path):
    """Repair-log binding + structural verification (v2.12
    item 6, Decision 3; شورا 2026-12-02).

    Scope: governed voice entries of the single-take era
    (applicability date on or after SINGLE_TAKE_FROM).
    Legacy-era entries keep the reference-only presence check
    in the V1 block, exactly as sealed.

    For entries first sealed on or after
    REPAIR_LOG_BINDING_FROM the log must be a HASH-BOUND
    binding — checks.repair_log {artifact, sha256}, resolved
    through _artifact_path; a bare reference string fails
    closed. Entries sealed before it (E11 is the specimen)
    keep their bare reference and are verified by a narrowly
    scoped compatible read of the narrative form the pipeline
    actually wrote ('Repair N' sections carrying 'Defect
    proof.' and 'Post-repair verification.' blocks).

    Verification is structural, never a truth judgement: the
    checker verifies the proof is PRESENT AND BOUND — each
    counted repair take stands on a DEFECTIVE-DISCARDED
    adjudication row for the take it replaces in the journal,
    the final take carries an ACCEPTED row, and the log holds
    exactly one Repair section per counted repair, each with
    a defect-proof block and a post-repair-verification
    block. Counts are two-sided: sections == repair_requests
    == journal repair rows (the journal equality itself is
    _tts_journal_errors'); sections present while
    repair_requests == 0 fails. Whether a defect was real
    stays a reviewer judgement.
    """
    if not _is_governed(entry) or base is None:
        return []
    checks = entry.get('checks')
    if not isinstance(checks, dict):
        return []
    repairs = checks.get('repair_requests')
    if not isinstance(repairs, int) or isinstance(repairs, bool) \
            or repairs < 0:
        return []
    app = _applicability_date(entry)
    if not _era_reached(app, SINGLE_TAKE_FROM,
                        _record_episode_number(record),
                        SINGLE_TAKE_FROM_EPISODE, none=False):
        return []
    errors = []
    if repairs > 0:
        rows = _journal_rows(entry, base, record, record_path)
        if rows is not None:
            repair_takes = []
            for row in rows:
                take = row.get('take')
                if row.get('status') == 'OK' \
                        and isinstance(take, str) \
                        and re.fullmatch(r'(r|repair)\d+', take) \
                        and take not in repair_takes:
                    repair_takes.append(take)
            repair_takes.sort(
                key=lambda t: int(re.search(r'\d+', t).group()))
            discarded = {row.get('take') for row in rows
                         if row.get('status')
                         == 'DEFECTIVE-DISCARDED'}
            accepted = {row.get('take') for row in rows
                        if row.get('status') == 'ACCEPTED'}
            for i, take in enumerate(repair_takes):
                replaced = 'main' if i == 0 else repair_takes[i - 1]
                if replaced not in discarded:
                    errors.append(
                        "stage 'voice' repair take " + take +
                        ' stands without a DEFECTIVE-DISCARDED '
                        'adjudication row for the take it '
                        'replaces (' + replaced + ') in the TTS '
                        'journal — a repair is the whole-take '
                        'regeneration of a take adjudicated '
                        'defective (v2.12 item 6, Decision 3)')
            if repair_takes \
                    and repair_takes[-1] not in accepted:
                errors.append(
                    "stage 'voice' final repair take " +
                    repair_takes[-1] + ' carries no ACCEPTED '
                    'adjudication row in the TTS journal — the '
                    'accepted take is named in the journal, '
                    'not only in prose (v2.12 item 6, '
                    'Decision 3)')
    log = checks.get('repair_log')
    moment, _precise = _first_seal(entry)
    hash_bound = moment is not None and moment.date() >= \
        _parse_date(REPAIR_LOG_BINDING_FROM)
    text = None
    if hash_bound:
        if log is None:
            pass  # repairs > 0 without a log: the V1 presence
            # check already reports it.
        elif not isinstance(log, dict) \
                or not isinstance(log.get('artifact'), str) \
                or not isinstance(log.get('sha256'), str):
            errors.append(
                "stage 'voice' checks.repair_log must be a "
                'hash-bound binding ({artifact, sha256}) for '
                'entries first sealed on or after ' +
                REPAIR_LOG_BINDING_FROM + ' — a bare reference '
                'is editable after sealing without detection '
                'and fails closed (v2.12 item 6, Decision 3)')
        else:
            try:
                path = _artifact_path(base, log['artifact'])
            except ValueError:
                errors.append(
                    "stage 'voice' repair_log path escapes the "
                    'record directory: ' + log['artifact'])
                path = None
            if path is not None:
                if not path.is_file():
                    errors.append(
                        "stage 'voice' repair_log is missing: "
                        + str(path))
                elif _digest(path.read_bytes()) != log['sha256']:
                    errors.append(
                        "stage 'voice' repair_log has changed "
                        'since it was bound (SHA-256 mismatch): '
                        + str(path))
                else:
                    text = path.read_text(encoding='utf-8',
                                          errors='replace')
    elif isinstance(log, str) and log.strip():
        try:
            path = _artifact_path(base, log)
        except ValueError:
            path = None
            if repairs > 0:
                errors.append(
                    "stage 'voice' repair_log path escapes the "
                    'record directory: ' + log)
        if path is not None and path.is_file():
            text = path.read_text(encoding='utf-8',
                                  errors='replace')
        elif path is not None and repairs > 0:
            errors.append(
                "stage 'voice' repair_log is missing: "
                + str(path))
    if text is not None:
        sections = _repair_sections(text)
        if sorted(sections) != list(range(1, repairs + 1)):
            errors.append(
                "stage 'voice' repair log holds Repair sections "
                + (', '.join(str(n) for n in sorted(sections))
                   or 'none') + ' but checks.repair_requests '
                'records ' + str(repairs) + ' — exactly one '
                '"Repair N" section per counted repair, counted '
                'two-sided (v2.12 item 6, Decision 3)')
        for n in range(1, repairs + 1):
            body = sections.get(n)
            if body is None:
                continue
            if not _repair_block_present(
                    body, 'Defect proof',
                    'Post-repair verification'):
                errors.append(
                    "stage 'voice' repair log section 'Repair " +
                    str(n) + "' carries no defect-proof block — "
                    'each repair logs its defect proof (v2.12 '
                    'item 6, Decision 3)')
            if not _repair_block_present(
                    body, 'Post-repair verification'):
                errors.append(
                    "stage 'voice' repair log section 'Repair " +
                    str(n) + "' carries no post-repair-"
                    'verification block — each repair logs how '
                    'the replacement take was verified (v2.12 '
                    'item 6, Decision 3)')
    return errors


def _evidence_errors(base, stage, entry, ep_num=None):
    """Text-lock evidence binding (audit 2026-11-22, findings 7/14).

    A text_lock entry dated on or after EVIDENCE_FROM must bind
    its evidence files by hash in ``evidence``; each bound file
    must exist beside the record and still match. Older entries
    verify exactly as before. Programme item (k): from
    EVIDENCE_FROM_EPISODE the episode key decides whenever the
    record carries an episode identity.
    """
    if stage != 'text_lock':
        return []
    entry_date = _applicability_date(entry)
    if not _era_reached(entry_date, EVIDENCE_FROM, ep_num,
                        EVIDENCE_FROM_EPISODE, none=True):
        return []
    evidence = entry.get('evidence')
    if not isinstance(evidence, dict) \
            or not isinstance(evidence.get('files'), dict) \
            or not evidence['files']:
        return ["stage 'text_lock' must bind its evidence in 'evidence' "
                '({files: {name: {artifact, sha256}}, reviewer}) — the '
                'independent review sheet and the claim ledger, by hash '
                '(audit 2026-11-22)']
    errors = []
    reviewer = evidence.get('reviewer')
    if not isinstance(reviewer, str) or not reviewer.strip():
        errors.append("stage 'text_lock' evidence must name the "
                      'independent reviewer')
    for name, spec in sorted(evidence['files'].items()):
        if not isinstance(spec, dict) \
                or not isinstance(spec.get('artifact'), str) \
                or not isinstance(spec.get('sha256'), str):
            errors.append("stage 'text_lock' evidence file '" + str(name) +
                          "' must record {artifact, sha256}")
            continue
        try:
            p = _artifact_path(base, spec['artifact'])
        except ValueError:
            errors.append("stage 'text_lock' evidence file '" + name +
                          "' path escapes the record directory: " +
                          spec['artifact'])
            continue
        if not p.is_file():
            errors.append("stage 'text_lock' evidence file '" + name +
                          "' is missing: " + str(p))
        elif _digest(p.read_bytes()) != spec['sha256']:
            errors.append("stage 'text_lock' evidence file '" + name +
                          "' has changed since it was bound (SHA-256 "
                          'mismatch): ' + str(p))
        else:
            errors.extend(_evidence_content_errors(name, p))
    return errors


def _fold_quote_marks(s):
    """Typographic quote marks folded to their straight
    forms (v2.11, Class C): a declared passage and its
    occurrence may legitimately differ in mark style —
    curly in the source document, straight in the plan —
    and the difference is typography, not wording."""
    return (s.replace('\u201c', '"').replace('\u201d', '"')
             .replace('\u2018', "'").replace('\u2019', "'"))


def _x7_binds(entry):
    """Whether the X7 quote-plan regime binds `entry`
    (v2.11, Class C, item 13).

    Until this batch the machine half of X7 keyed on
    PROOF_FROM — the PROOFING era, a different rule's
    release — and a dateless entry escaped entirely. The
    attestation-date trigger is deleted: applicability is
    X7's OWN rule binding under the DATE machinery
    (`_rule_binds` on the applicability date), so the
    adoption day binds, a governed entry's forged declared
    date does not escape (applicability follows the first
    seal), an absent or unparseable date binds (fail
    closed), and a pre-adoption entry — which carries no
    X7 attestation — keeps its era exactly as the sealed
    corpus does.

    v2.11 Batch 17 (B17-11c; CONTROL-PLAN CP-1): a GOVERNED
    entry binds unconditionally. The date machinery keys X7
    to its rule-release date (2.10 -> 2026-11-25), one day
    after the governance cutoff, so a governed text_lock
    first-sealed on the cutoff day itself escaped the plan
    check while every other governed check bound it.
    Governance is the regime; the release-date path remains
    only for grandfathered entries, whose era the sealed
    corpus fixes."""
    if _is_governed(entry):
        return True
    return _rule_binds('text_lock', 'X7',
                       _applicability_date(entry))


def _declared_quote_plan(base, entry):
    """The entry's declared quote plan: (plan, errors).

    `plan` is the validated list of {text, source} entries
    the author declared, or None when no usable plan
    exists; `errors` is then the plan verdict of its
    owning check (X7): an INCOMPLETE marker when no plan
    is bound (required text_lock data absent — Batch 1,
    F-28), a failure line when a bound plan cannot be read
    or is malformed (a declared plan that cannot be
    checked fails closed, v2.10 X7). Consumers other than
    X7 use the plan only; the errors are recorded once,
    by `_quote_plan_errors`."""
    evidence = entry.get('evidence')
    files = evidence.get('files') if isinstance(evidence, dict) \
        else None
    spec = files.get('quotes_plan') \
        if isinstance(files, dict) else None
    P = "stage 'text_lock' quotes_plan"
    if spec is None:
        return None, [_check_runner().incomplete_marker(
            "stage 'text_lock' quotes_plan check could not "
            'run: the entry binds no quotes_plan evidence, so '
            'the declared planned quotes are unverified by '
            'the machine half of X7 (v2.11, Class M1, F-28)')]
    if not isinstance(spec, dict) \
            or not isinstance(spec.get('artifact'), str):
        return None, [P + ' evidence is malformed (expected an '
                      '{artifact, sha256} binding) — a declared '
                      'quote plan that cannot be read fails closed '
                      '(v2.10, X7)']
    try:
        raw = _artifact_path(base, spec['artifact']).read_text(
            encoding='utf-8')
        plan = json.loads(raw)
    except (OSError, ValueError) as exc:
        return None, [P + ' cannot be read or parsed (' + str(exc)
                      + ') — a declared quote plan that cannot be '
                      'checked fails closed (v2.10, X7)']
    if not isinstance(plan, list) or any(
            not isinstance(q, dict)
            or not isinstance(q.get('text'), str)
            or not q['text'].strip() for q in plan):
        return None, [P + ' is malformed (expected a JSON list of '
                      '{text, source} entries with non-empty text) '
                      '(v2.10, X7)']
    return plan, []


def _quote_errors(base, entry):
    """Rule X5's mechanical half: declared quotations vs
    sources (v2.11, Class C, items 13–14).

    The quotations of a text lock are exactly the passages
    its quotes_plan DECLARES. Until this batch the check
    discovered quotations in the narration by pairing
    punctuation (`_extract_quotes`, deleted): the pairing
    promoted un-declared prose to quotations (the inch
    marks of `5'11"` and `6" pipe` paired with each other
    and fabricated a quotation out of the prose between
    them), escaped on mixed curly/straight marks, and
    dropped every span crossing a newline. Now each
    declared passage must appear verbatim in the packet's
    source-side corpus: files under sources/ or
    transcripts/, source-map.md and the research brief.
    The review sheet and the comparison are deliberately
    NOT corpus — they quote the script itself, so a match
    there would prove nothing. The episode's own claim
    ledger is NOT corpus either (Batch 15, H14): the
    ledger restates the script's claims, so a fabricated
    quotation repeated only there proved itself.
    Comparison is whitespace-normalised, mark-folded and
    case-insensitive. Entries the X7 regime does not bind
    carry no declared passages; a bound plan's own
    verdicts (absent, malformed, unreadable) are recorded
    by `_quote_plan_errors`, never duplicated here."""
    if not _x7_binds(entry):
        return []
    plan, _plan_errors = _declared_quote_plan(base, entry)
    if not plan:
        return []
    corpus_files = []
    for sub in ('sources', 'transcripts'):
        folder = Path(base) / sub
        if folder.is_dir():
            corpus_files.extend(
                p for p in sorted(folder.rglob('*')) if p.is_file())
    # Batch 17 (B17-11; Hark seed r6v): the claim ledger
    # is not corpus WHEREVER it sits. H14 excluded it by
    # location (the packet root scan never picked it
    # up), so a ledger filed under sources/ or
    # transcripts/ silently joined the corpus and a
    # fabricated quotation restated only there verified
    # itself. The exclusion is a content rule: a file
    # bound as the entry's claim_ledger evidence, or
    # whose first line is a CSV header naming a claim
    # column (the csv-claim-header signature), is never
    # corpus.
    _ledger_paths = set()
    _ev = entry.get('evidence')
    _ev_files = _ev.get('files') if isinstance(_ev, dict) \
        else None
    _ledger_spec = _ev_files.get('claim_ledger') \
        if isinstance(_ev_files, dict) else None
    if isinstance(_ledger_spec, dict) \
            and isinstance(_ledger_spec.get('artifact'), str):
        try:
            _ledger_paths.add(_artifact_path(
                base, _ledger_spec['artifact']).resolve())
        except (OSError, ValueError):
            pass

    def _is_claim_ledger(p):
        try:
            if p.resolve() in _ledger_paths:
                return True
            first = p.read_text(
                encoding='utf-8', errors='ignore'
            ).splitlines()[0]
        except (OSError, IndexError):
            return False
        fields = [f.strip().strip('"').lower()
                  for f in first.split(',')]
        return 'claim' in fields

    corpus_files = [p for p in corpus_files
                    if not _is_claim_ledger(p)]
    # Case-insensitive name matching (R5-#7/#28): the real packet
    # file is research-brief.md, which the old case-sensitive
    # '*Research_Brief*' glob never matched — the brief silently
    # dropped out of the corpus. The claim ledger is excluded
    # by rule (H14, above), not by a matching accident.
    for p in sorted(Path(base).iterdir()):
        if not p.is_file():
            continue
        name = p.name.lower()
        if name == 'source-map.md' \
                or ('research' in name and 'brief' in name):
            if p not in corpus_files:
                corpus_files.append(p)
    if not corpus_files:
        return ["stage 'text_lock' quotes_plan declares verbatim "
                'quotations but the packet holds no source-side '
                'corpus (sources/, transcripts/, source-map.md, '
                'research brief) to verify them '
                'against [X5]']
    norm = lambda s: re.sub(r'\s+', ' ',
                            _fold_quote_marks(s)).strip().lower()
    corpus = norm('\n'.join(
        p.read_text(encoding='utf-8', errors='ignore')
        for p in corpus_files))
    missing = [q['text'] for q in plan
               if norm(q['text']) not in corpus]
    return ["stage 'text_lock' declared quotation is not found "
            'verbatim in the packet source corpus [X5]: "'
            + q[:80] + '"' for q in missing]


def _proof_errors(base, entry):
    """Rule A4's mechanical half (v2.9, item 17; audit-3 #12).

    The text_lock X-rules are attestations, and before v2.9
    NOTHING in the seal path ever ran the proofing tool —
    proof_narration.py existed but was invoked by no gate.
    For entries dated on/after PROOF_FROM, the bound
    narration is proofed here at record and verify time
    (v2.11, Class M2: the claim became true when this check
    joined the ONE shared check set — before that,
    record_stage never called it): US
    spelling (British map + the vendored dictionary), doubled
    words, and the grammar-slip classes. The episode's
    allowlist — proper nouns and terms the proof would flag —
    is episode data: an evidence file named 'proof_allowlist'
    in the entry's evidence binding (hash-bound like every
    evidence file), JSON list or one word per line.
    """
    entry_date = _applicability_date(entry)
    if entry_date is None \
            or entry_date < _parse_date(PROOF_FROM):
        return []
    rel = entry.get('artifact')
    if not isinstance(rel, str):
        return []
    # v2.11 (Class C): the narration is the entry's
    # seal-bound artifact, identified by the binding — the
    # filename-suffix test that let a narration not ending
    # in .md escape the proof is deleted, here and in the
    # quote checks alike.
    try:
        narration = _artifact_path(base, rel).read_text(
            encoding='utf-8')
    except (OSError, ValueError):
        # v2.11 (Class M1, F-29): inside the proofing era, an
        # unreadable narration means the proof could not run —
        # INCOMPLETE, not a silent pass.
        return [_check_runner().incomplete_marker(
            "stage 'text_lock' proofing check could not run: "
            'the bound narration at ' + rel + ' could not be '
            'read (v2.11, Class M1, F-29)')]
    allow = set()
    evidence = entry.get('evidence')
    files = evidence.get('files') if isinstance(evidence, dict) \
        else None
    spec = files.get('proof_allowlist') \
        if isinstance(files, dict) else None
    if isinstance(spec, dict) \
            and isinstance(spec.get('artifact'), str):
        try:
            raw = _artifact_path(base, spec['artifact']).read_text(
                encoding='utf-8')
            try:
                allow = {str(x).lower() for x in json.loads(raw)}
            except ValueError:
                allow = {ln.strip().lower()
                         for ln in raw.splitlines() if ln.strip()}
        except (OSError, ValueError):
            pass  # the binding itself is _evidence_errors' call
    import importlib.util
    tool = Path(__file__).resolve().parents[3] \
        / 'FROZEN_FORMAT_V1' / 'tools' / 'proof_narration.py'
    spec_m = importlib.util.spec_from_file_location(
        'proof_narration', tool)
    module = importlib.util.module_from_spec(spec_m)
    spec_m.loader.exec_module(module)
    violations, _notes = module.proof(narration, allow)
    return ["stage 'text_lock' narration fails the A4 proof: "
            + v for v in violations]


def _quote_plan_errors(base, entry):
    """Rule X7's mechanical half (v2.10, lab F-QUOTE-1).

    The fidelity model binds every QuoteCard's text to the
    locked narration (validator A3) — a verbatim source
    quote the narration never speaks has no QuoteCard path.
    In the lab that failure surfaced only at scene stage,
    AFTER text_lock and voice were sealed, because nothing
    at text stage asked what the episode planned to quote.
    X7 is the forcing function: its attestation ('done' —
    na is never valid for X7) declares the planned quotes,
    and the entry's evidence binds a 'quotes_plan' file (a
    JSON list of {text, source}, hash-bound like every
    evidence file); this check verifies each planned
    quotation against the bound narration HERE, at text
    lock: it must align as a contiguous passage under A3's
    own alignment (validate_shotlist._align_passage) and
    must not drop a negation that governs it (A3's coverage
    rule, narrowed at v2.12 — X7-A3: clause-local, via
    validate_shotlist._dropped_negation).

    v2.11 (Class C, item 13): the plan binding is required
    text_lock data, with no attestation-date trigger and
    no opt-in — the check runs whenever X7 binds the entry
    (`_x7_binds`; before this batch it borrowed the
    proofing era's date and let a dateless entry escape).
    An unbound plan records INCOMPLETE (Batch 1, F-28); a
    bound-but-malformed plan fails closed. The narration
    is the entry's seal-bound artifact, identified by the
    binding: the filename-suffix path that let a narration
    not ending in .md escape is deleted, and byte_source
    is no substitute for the bound narration — an absent
    one records INCOMPLETE (F-26)."""
    if not _x7_binds(entry):
        return []
    plan, errors = _declared_quote_plan(base, entry)
    if plan is None:
        return errors
    P = "stage 'text_lock' quotes_plan"
    rel = entry.get('artifact')
    if not isinstance(rel, str):
        return []
    try:
        narration = _artifact_path(base, rel).read_text(
            encoding='utf-8')
    except (OSError, ValueError):
        # v2.11 (Class M1, F-26): the plan is bound but the
        # narration it must be checked against cannot be read
        # — the comparison could not run. INCOMPLETE (the
        # binding's own integrity remains _evidence_errors'
        # call, as before).
        return [_check_runner().incomplete_marker(
            P + ' check could not run: the bound narration at '
            + rel + ' could not be read (v2.11, Class M1, '
            'F-26)')]
    tools_dir = Path(__file__).resolve().parents[3] \
        / 'FROZEN_FORMAT_V1' / 'tools'
    sys.path.insert(0, str(tools_dir))
    import importlib.util
    spec_m = importlib.util.spec_from_file_location(
        'validate_shotlist', tools_dir / 'validate_shotlist.py')
    module = importlib.util.module_from_spec(spec_m)
    spec_m.loader.exec_module(module)
    locked_toks = narration.split()
    errors = []
    for q in plan:
        shown_toks = q['text'].split()
        found = module._align_passage(shown_toks, locked_toks)
        if found is None:
            errors.append(
                P + ': planned quote is not a contiguous '
                'passage of the locked narration: "'
                + q['text'][:80] + '" — it cannot become a '
                'QuoteCard (A3 binds quote text to the '
                'narration); fix it at text lock, not at '
                'scene stage (v2.10, lab F-QUOTE-1)')
            continue
        j0, groups = found
        span = max((g[1][-1] for g in groups), default=-1) + 1
        # v2.12 (X7-A3 narrowing): the negation scan is the
        # validator's own _dropped_negation — one
        # implementation for both carriers of the heuristic;
        # only a negation in the quote's own clause segment
        # governs it.
        bad = module._dropped_negation(locked_toks, j0, span)
        if bad is not None:
            errors.append(
                P + ': planned quote drops the negation '
                + repr(bad) + ' of its locked '
                'sentence — a quotation may not reverse '
                'the sentence\'s meaning (v2.10, X7; A3 '
                'negation coverage)')
    return errors


# ------------------------------------------------------------------
# The ONE shared per-stage check set (v2.11, Class M2, item 10).
#
# Until this batch the three verdict paths assembled their own
# lists: verify_stage ran the stage rules + evidence + the
# text_lock trio, record_stage ran only the stage rules +
# evidence (a fabricated-quote packet RECORDED clean and failed
# only later, at verify), and the transition path
# (_previous_stage_errors) ran only the stage rules. A check
# added to one path silently did not exist on the others.
#
# STAGE_CHECKS is the single registry: every adapter takes
# (record, stage, entry, base, record_path) and returns error
# strings. record_stage, _previous_stage_errors and
# verify_stage ALL call stage_check_errors — there is no second
# assembly left to bypass. (Batch 17, B17-10c: the former
# quotes adapter is DELETED — it had returned []
# unconditionally since Batch 15 moved X5's mechanical half
# into stage_rule_errors; the live quote checks are
# _stage_check_proof and _stage_check_quote_plan, and the
# CONTROL-PLAN "seal:quotes" row is deleted with it. No live
# consumer existed: the adapter's only output was the empty
# list on every path.) The verify-only whole-record checks
# (_all_artifacts_errors, _chain_errors, _date_errors,
# _receipt_chain_errors) stay verify-side: they are properties
# of the whole record, not of one stage entry. status() stays
# on stage_rule_errors alone — it is a display surface, not a
# verdict path.
# ------------------------------------------------------------------

def _stage_check_rules(record, stage, entry, base,
                       record_path=None):
    return stage_rule_errors(record, stage, entry, base=base,
                             record_path=record_path)


def _stage_check_evidence(record, stage, entry, base,
                          record_path=None):
    return _evidence_errors(base, stage, entry,
                            ep_num=_record_episode_number(record))


def _stage_check_proof(record, stage, entry, base,
                       record_path=None):
    if stage != 'text_lock' or not (rules_bound(record)
                                    or _markerless_governed(
                                        record, entry)):
        # Legacy records (no stage_rules marker) are
        # rules-vacuous by the system's own doctrine — the
        # trio never adjudicated them, and the shared set
        # must not start doing so on the transition path
        # (the shipped e3/e4/e5 packets are the standing
        # proof: their quotations predate the corpus rule).
        # v2.11 Batch 17 (B17-11c; CONTROL-PLAN CP-1): a
        # MARKERLESS GOVERNED record is not legacy —
        # stage_rule_errors already judges it by the full
        # current set (H10), and the transition-path adapters
        # now apply the same predicate, so the A4 proof runs
        # there too. The marker is not a regime selector.
        return []
    return _proof_errors(base, entry)


def _stage_check_quote_plan(record, stage, entry, base,
                            record_path=None):
    if stage != 'text_lock' or not (rules_bound(record)
                                    or _markerless_governed(
                                        record, entry)):
        # Legacy records (no stage_rules marker) are
        # rules-vacuous by the system's own doctrine — the
        # trio never adjudicated them, and the shared set
        # must not start doing so on the transition path
        # (the shipped e3/e4/e5 packets are the standing
        # proof: their quotations predate the corpus rule).
        # v2.11 Batch 17 (B17-11c; CONTROL-PLAN CP-1): the
        # markerless-governed carve-out of _stage_check_proof
        # applies here identically — the X7 plan check runs
        # on the transition path for governed records, with
        # or without the marker.
        return []
    return _quote_plan_errors(base, entry)


STAGE_CHECKS = (
    _stage_check_rules,
    _stage_check_evidence,
    _stage_check_proof,
    _stage_check_quote_plan,
)


def stage_check_errors(record, stage, entry, base=None,
                       record_path=None):
    """The shared complete per-stage check set — the ONLY
    assembly the record, transition and verify paths run
    (v2.11, Class M2, item 10).

    Closed packets (docs/ledger/closed-packets.json) are the
    one carve-out, and it is total: for a closed record this
    set is empty — no rule is re-derived, no receipt is
    re-judged against today's gate code, no register row is
    consulted. The verdict for a closed stage is carried by
    verify_stage's hash family instead (the stage artifact's
    recorded SHA-256, _all_artifacts_errors over every
    recorded stage, _chain_errors, _date_errors,
    _receipt_chain_errors) — every one of which compares the
    record against its own recorded hashes and the bytes on
    disk, and none of which reads today's gate code.
    """
    closed, closed_errors = _closed_packet_paths()
    if closed_errors:
        return list(closed_errors)
    if closed and _is_closed_packet(record_path):
        return []
    errors = []
    for check in STAGE_CHECKS:
        errors.extend(check(record, stage, entry, base,
                            record_path))
    return errors


def _byte_source_errors(base, stage, entry):
    """Byte-source verification boundary (R5-#5).

    Honest boundary, stated plainly: the gate does NO network
    I/O. When a byte_source names a LOCAL path (``local_path``
    or ``path``), or its named release asset is already present
    beside the record, those bytes are hashed against the
    entry here. When it names only a remote release whose bytes
    are not present locally, the entry is reported by status()
    as 'in-release' and is UNVERIFIED IN THIS RUN — fetching is
    the caller's job, never the gate's.
    """
    src = entry.get('byte_source') if isinstance(entry, dict) else None
    if not isinstance(src, dict):
        return []
    candidates = []
    for key in ('local_path', 'path'):
        if isinstance(src.get(key), str):
            candidates.append(Path(base) / src[key])
    if isinstance(src.get('asset'), str):
        candidates.append(Path(base) / src['asset'])
    errors = []
    for cand in candidates:
        if cand.is_file() \
                and _digest(cand.read_bytes()) != entry.get('sha256'):
            errors.append(
                "stage '" + stage + "' byte_source bytes at " +
                str(cand) + ' do not match the recorded SHA-256 — '
                'the sealed bytes are not the bytes the source '
                'names (R5-#5)')
    return errors


def _all_artifacts_errors(record, base):
    """Recursive re-hash (R4-F): EVERY recorded stage's artifact
    is re-hashed, not only the stage under check — a tampered
    early artifact invalidates the chain's later seals. An
    absent artifact with a recorded byte_source is the
    in-release case, not an integrity failure; its locally
    present bytes are still hash-checked (_byte_source_errors).
    """
    errors = []
    stages = record.get('stages', {})
    if not isinstance(stages, dict):
        return errors
    for stage in STAGES:
        entry = stages.get(stage)
        if not isinstance(entry, dict):
            continue
        errors.extend(_byte_source_errors(base, stage, entry))
        try:
            p = _artifact_path(base, entry.get('artifact'))
        except (ValueError, TypeError):
            errors.append("stage '" + stage + "' artifact path is "
                          'invalid: ' + str(entry.get('artifact')))
            continue
        if not p.is_file():
            if not isinstance(entry.get('byte_source'), dict):
                errors.append(
                    "stage '" + stage + "' artifact is missing: " +
                    str(p) + ' — every recorded stage is re-hashed '
                    'at verify time (R4-F)')
            continue
        if _digest(p.read_bytes()) != entry.get('sha256'):
            errors.append(
                "stage '" + stage + "' artifact has changed since "
                'it was recorded (SHA-256 mismatch): ' + str(p) +
                ' — every recorded stage is re-hashed at verify '
                'time (R4-F)')
    return errors


def verify_stage(path, stage):
    """Raise ValueError unless `stage` is recorded, intact and rule-clean."""
    if stage not in STAGES:
        raise ValueError('Unknown episode stage: ' + str(stage))
    record = load(path)
    base = Path(path).parent
    entry = record.get('stages', {}).get(stage)
    if not entry:
        raise ValueError(
            "Stage rules: stage '" + stage + "' is not recorded in the episode "
            'state record (' + str(path) + ').')
    p = _artifact_path(base, entry['artifact'])
    if not p.is_file():
        # Absent artifact: with a recorded byte_source this is
        # the in-release case, not an integrity failure — the
        # same boundary _all_artifacts_errors applies (the
        # sealed bytes live in the named release; the gate has
        # no network and verifies them at the publication
        # boundary instead). The stage's rule errors below
        # still run and may BLOCK on bindings they cannot
        # resolve. Without a byte_source, an absent artifact
        # fails closed as before. A PRESENT artifact whose hash
        # differs always fails (next check).
        if not isinstance(entry.get('byte_source'), dict):
            raise ValueError(
                "Stage rules: the recorded '" + stage + "' artifact is missing or "
                'has changed since it was recorded: ' + str(p) +
                _byte_source_note(entry))
    elif _digest(p.read_bytes()) != entry['sha256']:
        raise ValueError(
            "Stage rules: the recorded '" + stage + "' artifact is missing or "
            'has changed since it was recorded: ' + str(p) +
            _byte_source_note(entry))
    errors = stage_check_errors(record, stage, entry, base=base,
                                record_path=path)
    errors.extend(_all_artifacts_errors(record, base))
    errors.extend(_chain_errors(record))
    errors.extend(_date_errors(record))
    errors.extend(_receipt_chain_errors(record))
    if errors:
        raise ValueError(
            "Stage rules: stage '" + stage + "' violates hard rules: " +
            '; '.join(errors))
    return stage


def status(path):
    record = load(path)
    base = Path(path).parent
    bound = rules_bound(record)
    out = {}
    for stage in STAGES:
        entry = record.get('stages', {}).get(stage)
        if not entry:
            out[stage] = 'missing'
            continue
        p = _artifact_path(base, entry['artifact'])
        if not p.is_file():
            # Item N (audit 2026-11-22): a markerless record's stages
            # are rules-vacuous by construction; say so, and say when
            # absent bytes live in a named release instead of a bare
            # STALE.
            out[stage] = ('in-release'
                          if isinstance(entry.get('byte_source'), dict)
                          else 'STALE')
        elif not stage_valid(record, base, stage):
            out[stage] = 'STALE'
        elif bound:
            # Rule-cleanliness (R5-#11): 'recorded' means the
            # entry is intact AND hard-rule clean; a rule-dirty
            # entry reports a distinct blocked state naming the
            # failing rules, never a plain 'recorded'.
            errs = stage_rule_errors(record, stage, entry,
                                     base=base, record_path=path)
            if not errs:
                out[stage] = 'recorded'
            else:
                named = sorted(set(re.findall(
                    r'\b([A-Z]\d{1,2})\b', ' '.join(errs))))
                out[stage] = ('blocked: ' + ', '.join(named)
                              if named else 'blocked')
        else:
            out[stage] = 'legacy-recorded'
    return out


def _previous_stage_errors(record, base, prev, record_path=None):
    """The ONE previous-stage validation (audit 2026-11-22, item G).

    record_stage and verify_previous both call this, so what
    recording accepted is exactly what the transition gate later
    demands: the previous entry exists, its artifact is present
    and hash-intact, and the entry passes the ONE shared check
    set (v2.11, Class M2, item 10: stage_check_errors — the same
    set record and verify run, so a fabricated quote now fails
    at the transition exactly as at verify).
    """
    entry = record.get('stages', {}).get(prev)
    if not entry:
        return ["the previous stage '" + prev + "' is not recorded"]
    p = _artifact_path(base, entry['artifact'])
    if not p.is_file():
        return ["the recorded '" + prev + "' artifact is missing: " +
                str(p) + _byte_source_note(entry)]
    if _digest(p.read_bytes()) != entry['sha256']:
        return ["the recorded '" + prev + "' artifact has changed since "
                'it was recorded (SHA-256 mismatch): ' + str(p)]
    return stage_check_errors(record, prev, entry, base=base,
                              record_path=record_path)


def verify_previous(path, transition):
    """Raise ValueError unless the stage before `transition` is recorded and intact."""
    if transition not in PREVIOUS:
        raise ValueError('Unknown gated transition: ' + str(transition))
    record = load(path)
    base = Path(path).parent
    prev = PREVIOUS[transition]
    errors = _previous_stage_errors(record, base, prev, record_path=path)
    if errors:
        raise ValueError(
            "Stage gate: cannot run " + transition + " - the recorded '" +
            prev + "' stage is missing or violates hard rules: " +
            '; '.join(errors) +
            '. Record it first; off-pipeline work is invalid (AGENTS.md).')
    chain = _chain_errors(record)
    if chain:
        raise ValueError(
            "Stage gate: cannot run " + transition + ' - ' +
            '; '.join(chain))
    dates = _date_errors(record)
    if dates:
        raise ValueError(
            "Stage gate: cannot run " + transition + ' - ' +
            '; '.join(dates))
    seals = _receipt_chain_errors(record)
    if seals:
        raise ValueError(
            "Stage gate: cannot run " + transition + ' - ' +
            '; '.join(seals))
    integrity = _all_artifacts_errors(record, base)
    if integrity:
        raise ValueError(
            "Stage gate: cannot run " + transition + ' - ' +
            '; '.join(integrity))
    return prev


def record_stage(path, stage, artifact, recorded_by, on=None,
                 checks=None, attestations=None, cold_review=None,
                 stills_review=None, byte_source=None, evidence=None,
                 backfill_register=None, preflight=None,
                 library_version=None, factual_review=None,
                 catalogue_topic=None, catalogue_path=None,
                 demand_evidence=None, line_checklist=None,
                 comparison_evidence=None,
                 claim_verification=None):
    if stage not in STAGES:
        raise ValueError('Unknown episode stage: ' + str(stage))
    path = Path(path)
    base = path.parent
    if path.exists():
        # Batch 16 (Class S, A1): the planted-seal refusal
        # runs on the RAW entry before load() — a planted
        # file's chain digest is invalid by construction,
        # so load() would report only a generic alteration
        # and the plant would never be named. An entry for
        # THIS stage carrying a sealed_on without the
        # complete prior-seal shape (artifact + sha256 +
        # prev_digest + recorded_by — verified present on
        # every shipped episode's entries) is refused here,
        # by name; everything else falls through to load().
        try:
            _raw = json.loads(path.read_bytes().decode('utf-8'))
        except Exception:
            _raw = None
        _raw_entry = (_raw.get('stages', {}).get(stage)
                      if isinstance(_raw, dict) else None)
        if isinstance(_raw_entry, dict) \
                and isinstance(_raw_entry.get('sealed_on'), str) \
                and _raw_entry['sealed_on'].strip() \
                and not (
                    isinstance(_raw_entry.get('artifact'), str)
                    and isinstance(_raw_entry.get('sha256'), str)
                    and 'prev_digest' in _raw_entry
                    and isinstance(_raw_entry.get('recorded_by'),
                                   str)):
            raise ValueError(
                "Cannot record stage '" + stage + "': the "
                'existing entry carries a sealed_on ('
                + _raw_entry['sealed_on'] + ') but is not a '
                'complete prior seal (it lacks the '
                'artifact/sha256/prev_digest/recorded_by '
                'shape a real seal carries) — a planted '
                'first seal is refused, not preserved '
                '(v2.11 Batch 16, Class S, A1)')
        record = load(path)
    else:
        record = {'schema': SCHEMA, 'episode': base.name, 'stages': {},
                  'stage_rules': RULES_MARKER}
    # Library pin (architecture migration step 6, synthesis
    # §5/§10): an episode renders against ONE pinned library
    # version, named at the top level of its record. The pin
    # is set at creation (or adopted by the first record call
    # that names one) and is immutable afterwards — a
    # different version on a later record is refused, never
    # silently re-pinned. The field rides inside the sealed
    # record, so the state seal covers it; records without
    # the field (every episode sealed before lib-2.12) are
    # untouched and check exactly as before.
    if library_version is not None:
        if not isinstance(library_version, str) \
                or not library_version.strip():
            raise ValueError(
                'library_version must be a non-empty tag string')
        pinned = record.get('library_version')
        if pinned is not None and pinned != library_version:
            raise ValueError(
                "Cannot record stage '" + stage + "': this "
                'episode is pinned to library ' + repr(pinned)
                + '; refusing to re-pin to '
                + repr(library_version) + ' mid-episode')
        record['library_version'] = library_version
    # Round 8 (re-attack 4, D-NEW1): a record whose slug
    # claims an episode number the canonical catalogue
    # already lists as PUBLISHED is refused at the
    # identity-establishing step (a fresh record, or its
    # topic stage) — a published identity is a refusal,
    # not a downgrade. Without this, a packet claiming
    # e14 while episode 15 is in production keys every
    # episode-keyed mandate (catalogue marking, audio
    # seal, root-fix binding) to episode 14 and switches
    # them off. Judged only where identity is
    # established, so corrections to a published
    # episode's later stages are untouched; the
    # catalogue is read best-effort (an unreadable
    # catalogue is bound by the seal-side checks, not
    # by this refusal).
    _claimed_ep = _record_episode_number(record)
    if _claimed_ep is not None and (
            stage == 'topic' or not record.get('stages')):
        try:
            _cat_doc = json.loads(
                _canonical_catalogue_path().read_text(
                    encoding='utf-8'))
        except (OSError, ValueError):
            _cat_doc = None
        if isinstance(_cat_doc, dict):
            _pub_ns = [e.get('n')
                       for e in _cat_doc.get('published') or []
                       if isinstance(e, dict)
                       and isinstance(e.get('n'), int)]
            if _pub_ns and _claimed_ep <= max(_pub_ns):
                raise ValueError(
                    "Cannot record stage '" + stage
                    + "': this record's episode identity "
                    + repr(record.get('episode'))
                    + ' claims episode ' + str(_claimed_ep)
                    + ', which the series catalogue '
                    'already lists as published (latest '
                    'published episode '
                    + str(max(_pub_ns)) + ') — a slug '
                    'claiming a published episode number '
                    'is a refusal, not a downgrade to '
                    'that episode\'s era (gate fix '
                    'round 8)')
    art = _artifact_path(base, artifact)
    if not art.is_file():
        raise ValueError('Stage artifact missing: ' + str(art))
    if path.exists():
        # Recording runs the integrity scan over every already
        # recorded stage (R4-F, record-side): a tampered earlier
        # artifact blocks new seals over it.
        integrity = [e for e in _all_artifacts_errors(record, base)
                     if not e.startswith("stage '" + stage + "'")]
        if integrity:
            raise ValueError(
                "Cannot record stage '" + stage + "': the record's "
                'earlier stages fail the integrity scan: ' +
                '; '.join(integrity))
    prev = PREVIOUS.get(stage)
    prev_entry = record.get('stages', {}).get(prev) if prev else None
    if prev:
        # Item G: recording demands exactly what the transition
        # gate will demand later — existence, hash AND rules.
        prev_errors = _previous_stage_errors(record, base, prev,
                                             record_path=path)
        if prev_errors:
            raise ValueError(
                "Cannot record stage '" + stage + "': the previous stage '" +
                prev + "' is missing or invalid: " + '; '.join(prev_errors))
    entry_date = on or _today().isoformat()
    # Round 7: a caller handing the date as a date /
    # datetime instance means that day — normalise it
    # to its ISO string so the stored entry carries a
    # clean declared date and every check below (era,
    # backfill, monotonicity) judges the real day
    # instead of refusing the value's shape.
    if isinstance(entry_date, datetime):
        entry_date = entry_date.date().isoformat()
    elif isinstance(entry_date, date):
        entry_date = entry_date.isoformat()
    parsed = _parse_date(entry_date)
    # Round 4, E-F: the production marking. A topic
    # stage IS the start of production; from
    # PRODUCTION_CATALOGUE_FROM the recording must carry
    # the episode's catalogue topic + the catalogue path,
    # and the marking (catalogue_check.start_production)
    # is applied below as part of this record — before
    # this round no tool wrote `in_production` at all,
    # so the EndCard gate's SELF_TEASE prong judged a
    # field nothing set and an episode could promise
    # itself. The pair is refused on any other stage.
    if stage != 'topic' and (catalogue_topic is not None
                             or catalogue_path is not None):
        raise ValueError(
            "Cannot record stage '" + stage + "': the "
            'catalogue production marking belongs to the '
            'topic stage only (round 4, E-F)')
    if stage == 'topic':
        if (catalogue_topic is None) != \
                (catalogue_path is None):
            raise ValueError(
                "Cannot record stage 'topic': "
                '--catalogue-topic and --series-catalogue '
                'come as a pair (round 4, E-F)')
        # Round 7: the pair demand fails closed on an
        # UNDETERMINABLE era (none=True) — a record
        # with no episode identity and no parseable
        # date cannot prove it predates the mandate,
        # the same polarity as the marking checks
        # below and round 6's publication/seal sites.
        if catalogue_topic is None and _era_reached(
                parsed, PRODUCTION_CATALOGUE_FROM,
                _record_episode_number(record),
                PRODUCTION_CATALOGUE_FROM_EPISODE, none=True):
            raise ValueError(
                "Cannot record stage 'topic': a topic "
                'stage of episode '
                + str(PRODUCTION_CATALOGUE_FROM_EPISODE)
                + '+ (dated on/after '
                + PRODUCTION_CATALOGUE_FROM + ' in a '
                'record carrying no episode identity) '
                'must mark the episode in production in '
                'the series catalogue — pass '
                'catalogue_topic + catalogue_path '
                '(round 4, E-F)')
        # Round 8 (re-attack 4, D-NEW2, catalogue-state
        # form): an identity-less record whose declared
        # date predates the mandate still records into
        # the CURRENT production era when the catalogue
        # itself shows a production underway — the
        # catalogue's own state conflicts with the
        # declared identity, and the strictest treatment
        # applies. A topic stage recorded while an
        # episode stands in production must mark (and
        # start_production will refuse a second marking,
        # which is the correct verdict for a record that
        # is not that episode).
        if catalogue_topic is None \
                and _record_episode_number(record) is None:
            try:
                _cat_doc = json.loads(
                    _canonical_catalogue_path().read_text(
                        encoding='utf-8'))
            except (OSError, ValueError):
                _cat_doc = None
            if isinstance(_cat_doc, dict) \
                    and isinstance(
                        _cat_doc.get('in_production'), dict):
                raise ValueError(
                    "Cannot record stage 'topic': the "
                    'series catalogue already marks an '
                    'episode in production ('
                    + repr(_cat_doc['in_production'].get(
                        'topic'))
                    + '), so a topic stage recorded now '
                    'belongs to the current production '
                    'era whatever its declared date says '
                    '— pass catalogue_topic + '
                    'catalogue_path (gate fix round 8)')
    if parsed is not None:
        if parsed > _today():
            raise ValueError(
                "Cannot record stage '" + stage + "': date " + entry_date +
                ' is in the future — backdating and postdating are both '
                'closed (audit 2026-11-22, finding 5)')
        prev_date = _parse_date(prev_entry.get('date')) if prev_entry else None
        if prev_date is not None and parsed < prev_date:
            raise ValueError(
                "Cannot record stage '" + stage + "': date " + entry_date +
                " precedes the previous stage '" + prev + "' date " +
                prev_entry['date'] + ' — stage dates are monotone; a '
                're-sealed historical entry keeps its date visible next '
                'to its sealed_on (audit 2026-11-22, finding 5)')
    if not rules_bound(record) and (checks is not None
                                    or attestations is not None
                                    or cold_review is not None
                                    or stills_review is not None):
        # New-format data on a legacy record opts that record into the
        # stage-rules system from this stage on (explicit, recorded here).
        record['stage_rules'] = RULES_MARKER
    # First-seal governance (شورا decision, 2026-11-24): the
    # first seal is a full UTC timestamp, stored immutably at
    # first recording; re-recording a stage preserves the
    # original seal, so applicability never moves on a re-seal.
    existing_entry = record.get('stages', {}).get(stage)
    if isinstance(existing_entry, dict) \
            and isinstance(existing_entry.get('sealed_on'), str) \
            and existing_entry['sealed_on'].strip():
        # Batch 16 (Class S, verify-a A1): a first seal is
        # preserved only when the existing entry IS a
        # structurally complete prior seal (artifact +
        # sha256 + prev_digest + recorded_by — the shape
        # record_stage itself writes). An entry carrying
        # a bare sealed_on (a planted placeholder: a date
        # and some checks, no artifact binding) is not a
        # seal to preserve — recording over it would
        # launder the planted date into the new entry's
        # governance era. Refuse, loudly.
        complete_seal = (
            isinstance(existing_entry.get('artifact'), str)
            and isinstance(existing_entry.get('sha256'), str)
            and 'prev_digest' in existing_entry
            and isinstance(existing_entry.get('recorded_by'),
                           str))
        if not complete_seal:
            raise ValueError(
                "Cannot record stage '" + stage + "': the "
                'existing entry carries a sealed_on ('
                + existing_entry['sealed_on'] + ') but is '
                'not a complete prior seal (it lacks the '
                'artifact/sha256/prev_digest/recorded_by '
                'shape a real seal carries) — a planted '
                'first seal is refused, not preserved '
                '(v2.11 Batch 16, Class S, A1)')
        first_seal = existing_entry['sealed_on']
    else:
        # C2 (Batch 15): a NEW entry's first seal is the
        # module clock, always — the real clock in
        # production (the injectable override exists only
        # for tests; the CLI exposes no clock control).
        # The caller's --date is the
        # declared production date (kept in `date`, checked
        # monotone + not-future above) — it is NOT the seal:
        # a caller-chosen seal let a dirty lock sealed "at"
        # 2026-11-24 claim a pre-governance era its content
        # never had. Era derives from the first seal's
        # recorded content (the receipt chain), and the
        # seal itself is now a fact, not a claim.
        first_seal = _now().isoformat(
            timespec='seconds')
    entry = {
        'artifact': artifact,
        'sha256': _digest(art.read_bytes()),
        'date': entry_date,
        'recorded_by': recorded_by,
        'sealed_on': first_seal,
        'prev_digest': (_entry_digest(prev_entry)
                        if prev_entry is not None else None)}
    if preflight is not None:
        # D6 machine binding: {artifact, sha256} of the preflight
        # record carrying the window-gate results.
        pf = _artifact_path(base, preflight)
        if not pf.is_file():
            raise ValueError('Preflight record missing: ' + str(pf))
        entry['preflight'] = {'artifact': preflight,
                              'sha256': _digest(pf.read_bytes())}
    if stage == 'scene_sample':
        # Batch 17 (B17-2; Hark S-medium): the entry binds
        # the packet's overrides file as it stands at seal
        # time (its hash, or None when absent). The D6
        # excusal honors the file only while it still
        # hashes to this value — a row appended after the
        # seal is inert, where before it retroactively
        # excused the seal's BLOCKED items.
        ov_path = base / 'overrides.json'
        entry['overrides_sha256'] = (
            _digest(ov_path.read_bytes())
            if ov_path.is_file() else None)
    if backfill_register is not None:
        entry['backfill_register'] = backfill_register
    elif isinstance(existing_entry, dict) \
            and existing_entry.get('backfill_register'):
        entry['backfill_register'] = existing_entry['backfill_register']
    if checks is not None:
        entry['checks'] = checks
    if attestations is not None:
        entry['attestations'] = attestations
    if cold_review is not None:
        entry['cold_review'] = cold_review
    if stills_review is not None:
        entry['stills_review'] = stills_review
    if factual_review is not None:
        entry['factual_review'] = factual_review
    if demand_evidence is not None:
        entry['demand_evidence'] = demand_evidence
    # E19 defect fix: the comparison floor (M1) and X8 judges
    # read entry['comparison_evidence'] /
    # entry['claim_verification'], but the recorder had no
    # way to bind either — the first episode under both
    # rules could not seal comparison or text_lock at all.
    if comparison_evidence is not None:
        entry['comparison_evidence'] = comparison_evidence
    if claim_verification is not None:
        entry['claim_verification'] = claim_verification
    if line_checklist is not None:
        entry['line_checklist'] = line_checklist
    if byte_source is not None:
        if not isinstance(byte_source, dict) \
                or not byte_source.get('repo') \
                or not byte_source.get('tag'):
            raise ValueError(
                'byte_source must name at least the repo and release tag '
                'holding the sealed bytes')
        entry['byte_source'] = byte_source
    if evidence is not None:
        files = {}
        for name, rel in evidence.items():
            if name == 'reviewer':
                continue
            fpath = _artifact_path(base, rel)
            if not fpath.is_file():
                raise ValueError('Evidence file missing: ' + str(fpath))
            files[name] = {'artifact': rel,
                           'sha256': _digest(fpath.read_bytes())}
        entry['evidence'] = {'files': files,
                             'reviewer': evidence.get('reviewer')}
    # v2.12 item 6 (root fix): the recorder refuses absolute
    # binding paths at record time, across every bound field
    # the caller supplies — an absolute binding seals the
    # sealing machine's directory layout into the record, and
    # the seal then verifies only on that machine (the E12
    # voice defect). The stage artifact, the preflight path
    # and the evidence paths already refuse absolutes through
    # _artifact_path above; checks and the review kits are
    # stored verbatim, so they are scanned here.
    for label, structure in (('checks', checks),
                             ('cold_review', cold_review),
                             ('stills_review', stills_review),
                             ('factual_review', factual_review),
                             ('demand_evidence',
                              demand_evidence),
                             ('comparison_evidence',
                              comparison_evidence),
                             ('claim_verification',
                              claim_verification),
                             ('line_checklist',
                              line_checklist)):
        absolute = _absolute_binding_paths(structure)
        if absolute:
            raise ValueError(
                "Cannot record stage '" + stage + "': " + label +
                ' carries an absolute binding path (' +
                '; '.join(absolute) + ') — bindings are '
                'recorded packet-relative (v2.12 item 6)')
    if stage == 'scene_sample' \
            and (cold_review is not None
                 or stills_review is not None) \
            and _sample_web_review_removed(
                entry, ep_num=_record_episode_number(record)):
        raise ValueError(
            "Cannot record stage 'scene_sample': entries "
            "of episode "
            + str(SAMPLE_WEB_REVIEW_REMOVED_FROM_EPISODE)
            + "+ (dated on or after "
            + SAMPLE_WEB_REVIEW_REMOVED_FROM + " in a "
            "record carrying no episode identity) run on "
            "the one sample path, whose review is the "
            "deterministic pre-cut checks, the D16 factual "
            "pass and the owner's viewing of the finished "
            "film — the sample-stage web review (D13/D14) "
            "was removed, not made optional (programme "
            "item (m); docs/STAGE_RULES.md, D13/D14). Web "
            "review is kept for the final film only "
            "(full_render, F7/F8)")
    if _is_closed_packet(path):
        raise ValueError(
            "Cannot record stage '" + stage + "': the packet at " +
            str(path) + ' is closed (docs/ledger/closed-packets.json) '
            '— a closed packet is verified by its recorded artifact '
            'hashes only and is never rewritten (architecture-audit '
            'synthesis, 2026-12-03, migration step 2)')
    if rules_bound(record):
        errors = stage_check_errors(record, stage, entry,
                                    base=base, record_path=path)
        if errors:
            raise ValueError(
                "Cannot record stage '" + stage + "': hard-rule violations "
                '(docs/STAGE_RULES.md): ' + '; '.join(errors))
    if stage == 'scene_sample' and _is_governed(entry):
        # H4: the seal carries its human-readable diff — what
        # was verified and how, the config hash, the overrides
        # bound to this preflight record, the na answers.
        pf_rec, pf_err = _bound_preflight(
            entry, base, 'D6', 'no preflight binding')
        if not pf_err and isinstance(pf_rec, dict):
            binding = entry.get('preflight')
            want = binding.get('sha256') if isinstance(
                binding, dict) else None
            notes = ['loud override bound to this record ('
                     + str(row.get('by')) + ', '
                     + str(row.get('date')) + '): '
                     + str(row.get('reason'))
                     for row in _load_overrides(base)
                     if isinstance(row, dict)
                     and row.get('gate') == 'D6'
                     and want is not None
                     and row.get('preflight_sha256') == want]
            entry['seal_diff'] = _seal_diff(entry, base, pf_rec,
                                            notes)
    if stage == 'topic' and catalogue_topic is not None:
        # The marking itself, applied only once every
        # record-side check above has passed: the topic
        # leaves the queue into `in_production` in the
        # catalogue file, written in the publication
        # route's own format. A catalogue that refuses
        # (topic published, not queued, another episode
        # in production) refuses the record — nothing is
        # sealed over an unmarked production.
        cat_path = Path(catalogue_path)
        if not cat_path.is_absolute():
            cat_path = base / cat_path
        # Round 6 (re-attack A item 5 remainders): in
        # the production-marking era the marking binds
        # the CANONICAL catalogue and a topic that
        # belongs to THIS record. Before this round the
        # pair was written into whatever file the caller
        # named (a scratch copy marked cleanly, leaving
        # the canonical catalogue untouched) and any
        # queued topic was accepted for any record (an
        # e15 record marked 'Black Friday, 1869'). The
        # era test is the pair gate's own, so pre-era
        # records and identity-less fixtures keep the
        # old behaviour exactly.
        # Round 7 (re-attack NV-1/NV-2): the era test
        # read `_parse_date(date)` — the bare name
        # `date`, this module's imported datetime.date
        # CLASS, not this entry's declared date — so it
        # parsed to None on every record, and for a
        # record whose slug yields no episode number
        # (e15_bank_holiday, ep15-bank-holiday, '') the
        # era was never detected: the canonical-path
        # and slug/topic checks below were skipped and
        # the marking landed in a scratch catalogue.
        # The test now judges THIS entry's date (the
        # `parsed` the pair gate above already
        # computed), and an era that cannot be
        # determined at all takes the strictest
        # treatment (none=True) — the polarity round 6
        # applied at the publication and seal sites.
        _marking_era = _era_reached(
            parsed, PRODUCTION_CATALOGUE_FROM,
            _record_episode_number(record),
            PRODUCTION_CATALOGUE_FROM_EPISODE, none=True)
        try:
            cat_doc = json.loads(
                cat_path.read_text(encoding='utf-8'))
        except (OSError, ValueError) as exc:
            raise ValueError(
                "Cannot record stage 'topic': the series "
                'catalogue at ' + str(cat_path) + ' cannot '
                'be read for the production marking: '
                + str(exc)) from exc
        if _marking_era:
            if cat_path.resolve() \
                    != _canonical_catalogue_path().resolve():
                raise ValueError(
                    "Cannot record stage 'topic': the "
                    'production marking binds the canonical '
                    'series catalogue ('
                    + str(_canonical_catalogue_path())
                    + '), not ' + str(cat_path)
                    + ' — a marking written anywhere else '
                    'marks nothing the seal or the '
                    'publication route will read (gate fix '
                    'round 6)')
            _slug = str(record.get('episode') or '')
            _slug_tokens = {
                t for t in re.split(r'[^a-z0-9]+',
                                    _slug.lower())
                if t and not re.fullmatch(r'e\d+', t)}
            _topic_tokens = {
                t for t in re.split(
                    r'[^a-z0-9]+',
                    str(catalogue_topic).lower())
                if t and t not in ('the', 'of', 'a', 'an')}
            # Round 8 (re-attack 3, H3/H7): two round-6
            # shapes closed. (H7) The tripwire ran only
            # when the slug yielded an episode number, so
            # an eNN-less slug ('bank-holiday-1933') was
            # permanently exempt from the binding it most
            # needed; the binding now runs for every slug
            # carrying an INTERPRETABLE identity — a year
            # token, or a token the catalogue's own topics
            # use. A slug with no such token (a bare temp
            # name) is identity-less in the round-6 sense:
            # it has nothing for a topic to contradict,
            # and the canonical-path binding above plus
            # the era's pair demand still hold it. (H3)
            # Any one shared token used to bind, so
            # 'First Bank of the United States, 1791'
            # marked e15-bank-holiday on the word 'bank'
            # alone. The shared token must now be
            # DISTINGUISHING: a year both sides carry, or
            # a word few of the catalogue's own topics
            # carry (document frequency <= 2 over the
            # published + queue + in-production topics —
            # the catalogue is the authority on which of
            # its words are generic: 'bank' and 'panic'
            # recur across the series, 'holiday' names
            # one episode). And when the slug carries a
            # year, the topic must carry the same year —
            # a 1933 slug cannot mark an 1869 topic on a
            # shared word.
            def _tokset(text):
                return {
                    t for t in re.split(
                        r'[^a-z0-9]+', str(text).lower())
                    if t and t not in ('the', 'of', 'a',
                                       'an')}
            _df = {}
            for _sec in ('published', 'queue'):
                for _e in cat_doc.get(_sec) or []:
                    if isinstance(_e, dict) \
                            and isinstance(
                                _e.get('topic'), str):
                        for _t in _tokset(_e['topic']):
                            _df[_t] = _df.get(_t, 0) + 1
            _ip = cat_doc.get('in_production')
            if isinstance(_ip, dict) \
                    and isinstance(_ip.get('topic'), str):
                for _t in _tokset(_ip['topic']):
                    _df[_t] = _df.get(_t, 0) + 1

            def _is_year(tok):
                return len(tok) == 4 and tok.isdigit() \
                    and 1500 <= int(tok) <= 2099
            _slug_years = {t for t in _slug_tokens
                           if _is_year(t)}
            _topic_years = {t for t in _topic_tokens
                            if _is_year(t)}
            _interpretable = bool(_slug_years) or any(
                t in _df for t in _slug_tokens)
            if _interpretable and _slug_years \
                    and _topic_years \
                    and not (_slug_years & _topic_years):
                raise ValueError(
                    "Cannot record stage 'topic': the "
                    'catalogue topic '
                    + repr(catalogue_topic)
                    + ' carries year '
                    + repr(sorted(_topic_years))
                    + ' but this record\'s episode '
                    'identity ' + repr(_slug)
                    + ' carries '
                    + repr(sorted(_slug_years))
                    + ' — a marking names the episode it '
                    'belongs to, year included (gate fix '
                    'round 8)')
            if _interpretable:
                _shared = _slug_tokens & _topic_tokens
                _distinguishing = {
                    t for t in _shared
                    if t in _slug_years
                    or _df.get(t, 0) <= 2}
                if not _distinguishing:
                    raise ValueError(
                        "Cannot record stage 'topic': the "
                        'catalogue topic '
                        + repr(catalogue_topic)
                        + ' shares no distinguishing token '
                        'with this record\'s episode identity '
                        + repr(_slug)
                        + ' — the token(s) it shares ('
                        + repr(sorted(_shared))
                        + ') are generic across the series '
                        'catalogue, and a generic word cannot '
                        'bind a marking to an episode (gate '
                        'fix round 8; round 6 required any '
                        'shared token)')
        try:
            cat_doc = _catalogue_check().start_production(
                cat_doc, catalogue_topic)
        except ValueError as exc:
            raise ValueError(
                "Cannot record stage 'topic': " + str(exc)
            ) from exc
        cat_path.write_text(
            json.dumps(cat_doc, indent=1,
                       ensure_ascii=False) + '\n',
            encoding='utf-8')
    record.setdefault('stages', {})[stage] = entry
    record['state_sha256'] = _seal(record)
    path.write_bytes(_encode(record))
    return record


def discover(start):
    p = Path(start)
    if p.is_file():
        p = p.parent
    for depth, candidate in enumerate((p, *p.parents)):
        if depth > MAX_WALK:
            break
        f = candidate / STATE_NAME
        if f.is_file():
            return f
    return None


def _legacy_marker(start):
    """The explicit legacy marker near `start`, or None.

    A marker is a ``legacy-no-record.json`` file holding the
    episode name and the reason no state record exists. A marker
    that exists but is malformed fails closed — a broken excuse
    is not an excuse.
    """
    p = Path(start)
    if p.is_file():
        p = p.parent
    for depth, candidate in enumerate((p, *p.parents)):
        if depth > MAX_WALK:
            break
        f = candidate / LEGACY_MARKER
        if f.is_file():
            try:
                data = json.loads(f.read_text(encoding='utf-8'))
            except ValueError:
                data = None
            if not isinstance(data, dict) \
                    or not str(data.get('episode') or '').strip() \
                    or not str(data.get('reason') or '').strip():
                raise ValueError(
                    'Legacy marker ' + str(f) + ' is malformed: it must '
                    'name the episode and the reason no state record '
                    'exists ({"episode": ..., "reason": ...})')
            return f
    return None


def enforce_near(starts, transition):
    """Verify `transition`'s gate against the first state record found near
    any start path. Returns the record path, or None when an explicit
    legacy marker (``legacy-no-record.json``) covers the episode.

    A missing record with no marker raises (audit 2026-11-22,
    finding 2): absence used to disable the gates silently, so a
    typo'd path or a fresh checkout read as "legacy episode".
    """
    for start in starts:
        found = discover(start)
        if found is not None:
            verify_previous(found, transition)
            return found
    for start in starts:
        if _legacy_marker(start) is not None:
            return None
    raise ValueError(
        'Stage gate: no episode state record found near ' +
        ', '.join(str(s) for s in starts) + ' and no ' + LEGACY_MARKER +
        ' marker covers the episode — the gate fails closed rather than '
        'treating a missing record as a legacy episode (audit 2026-11-22)')
