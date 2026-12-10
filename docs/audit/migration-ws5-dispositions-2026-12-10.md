> Historical record: WS5 migration disposition inventory, 2026-12-10; active rules are in docs/RULES.md.

# WS5 dispositions — un-inventoried blockers, attestation classes, D12/D15/F8, seal consumers

Governing: migration implementation plan WS5 + red-team synthesis
(verdict 6 attacks 6/8/11, verdict 8 points 4/5/8). Registry rows
landed in `lean_contract.CHECK_REGISTRY` (97 → 102 conversions →
127 with these dispositions
and the face_box_shape site split) BEFORE `episode_state.py` was touched
for deletions. Absence is never a pass: a category member without
a verdict producer is `shadow` (reported, not deciding) until its
producer emits; trust/attestation/adjudication are named
carve-outs gating `release_ready`; scheduling/register/catalogue
are bookkeeping (named, reported, never gating visibility).

## Un-inventoried refusal groups → disposition

Seal/stage (episode_state.py): record integrity → precondition
`stage.record_integrity`; attestation coverage/shape + na bans →
carve-out `stage.attestation_coverage`; exceptions register →
bookkeeping; closed-packet list → bookkeeping; topic catalogue
marking (incl. start_production) → bookkeeping; text-lock
evidence → claim_binding shadow; X7 quote plan → claim_binding
shadow (X5 is the WS5 conversion); TTS journal → word_sync
shadow; voice alignment binding → word_sync shadow; repair log →
word_sync advisory; bound-preflight trust complex (D6/D15
resolution, hashes, receipt, staleness, face derivation,
root-fix/full_render/final_gates bindings) → carve-out
`stage.seal_trust_bindings`, one entry not split per sub-check;
named-FAIL adjudication → carve-out `stage.adjudication_release`.
D13/D14 historical records: deleted-with-reason for new entries,
bookkeeping for the sealed era (registry deliberately excludes
era-window rules).

Upload (youtube_upload.py / release_check.py): package metadata
→ precondition; 16:00 slot → bookkeeping; QC block →
final_viewing shadow; rights_status → licence_record shadow;
repair_note → bookkeeping; caption binding + read-back →
word_sync shadow; release record (cold-pass independence, owner
approval) → final_viewing shadow, already enforced by
release_check from E18; channel identity → precondition (P2
conversion, producer exists).

Render (render_chunks.py / package_render_inputs.py / render.yml):
preflight binding + verify-inputs → precondition; chunk
evidence, encode floor, join proof, assembly → render_integrity
shadow. Determinism consumer detail stays with F9 (shadow +
recalibrate, never retired on current record).

## Attestation rules (44) — classes

Machine-covered (6): M3, F1, P1, P2, P3, P7 — attestation
deleted from episode 18 (X5/X7 deletions reversed by
red-team landed 1 until stage.x5_exact_quote decides) (era-gated; sealed entries keep their
form), each with the machine check named in STAGE_RULES and a
real-path negative test. Pure-human (12): T1, T3, T4, M2, X6,
V7, D1, D2, D3, D8, D10, F5 — stay as the named human checklist;
no machine check enforces their fact, so deleting the
declaration would delete the only record the judgement happened.
Mixed (24): T2, T5, M1, X1, X2, X3, X4, V2, V3, V4, V5, V6, D4,
D5, D7, D9, D11, F2, F3, F4, F6, P4, P5, P6 — machine enforces
part, a human residue remains (named per rule in the inventory);
attestation stays until the residue is converted or the owner
rules it advisory. Deleting on hope is refused.

## D12/D15/F8 — one-step move, and why it is the flip's step

Producers emit measurements/records, no registry verdict; the
seal re-derives (D12 probe+manifest, D15 re-compute + waiver,
F8 hash/triage cross-checks). Moving authority in one step
requires, atomically: producer verdict emission hash-bound to
the same inputs, identical era predicates (grandfathered =
NOT_APPLICABLE), a gating consumer at the right stage (D12 is
scene_sample-scoped and excluded from the final_package report;
D15/F8 advisory can never gate), registry flip
(blocks_today/stages), verdict-channel plumbing
(producer_verdict_problems rejects stage.* ids in preflight
records today), and seal dispatch removal. That is exactly the
flip's per-check atomic swap (verdict 8 point 3): doing half of
it in WS5 would leave a window where producer and seal disagree
or a deciding check silently stops blocking. WS5 therefore
records the move and does not execute it; D12 stays deciding,
D15/F8 stay advisory-in-report with blocks_today=True until the
flip commit rewires their consumers.

## Seal removal — consumer inventory verdict: NOT removable in WS5

Live consumers of the seal/attestation engine remain:
youtube_upload (verify_stage, sealed deliverable, caption
binding; --state required), scripts/episode_state CLI,
stage_preflight, publication_step, script_locks, front_audio,
verify_and_sign_run_record, CI ledger self-check over every
episode-state.json. lean_contract consumers remain:
release_check (category_report/release_ready — the flip needs
it), render_chunks + package_render_inputs (excused_layers,
producer_verdict_problems), still_preflight, episode_state
itself. Deleting either today breaks the live route; the flip
is not in WS5 and the old system keeps deciding until E18's
shadow run agrees. The legacy hash verifier stays inside
episode_state (closed packets hash-only; E1/E6 git-external
assets). Step 0 is idempotent and branch-aware as recorded:
closed-packets.json already lists E13 (10 packets); E15 is NOT
closed here — it closes only once its publication verifies.
