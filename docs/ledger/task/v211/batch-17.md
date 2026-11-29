# Batch 17 — final red-team fix round (v2.11 line)

Base: main @ ed25a32 (code a3f4aa0). Branch: task/v211-batch17.
Design of record: `runtime/v211-triage/batch17-design-v2.md` (post-شورا
synthesis, 2026-11-28; council files batch17-council-mlai-opus.md /
-gemini.md / -xingchi.md in the same directory). Evidence of record:
`final-redteam-VERIFICATION.md` — 66 finding blocks, 44 CONFIRMED /
12 PARTIAL / 10 REFUTED, every verdict locally reproduced.
Baseline snapshot (pre-fix suite verdicts on a3f4aa0):
`runtime/v211-triage/batch17-baseline/`.

Standing invariants (batch-wide):
- INV-1 Absence is never a pass: every consumer declares its required
  sub-documents/entries; a missing one refuses. One shared predicate +
  one fixture generator.
- INV-2 One authority per quantity: one ResolvedSpec per episode, one
  deliverable-hash resolver, one frame-derived tolerance, one register
  loader. No consumer re-reads or re-derives.
- INV-3 Fixtures are minted by the real tools for EVERY persisted
  artifact kind; no hand-typed fixtures; no monkeypatching a gate or
  verifier under test, suite-wide.

Build order: Segment A (B17-1, B17-2, B17-11) → Segment B (B17-5,
B17-6, B17-9) → Segment C (B17-7, B17-8, B17-3, B17-4) → Segment D
(B17-10 + acceptance). Each segment: full checklist below, fixtures
for every item, per-group exit criteria declared BEFORE the fix,
coordinator two-stage acceptance per segment.

## Segment A — trust + authority

### B17-1 Seal binding + keying (Q1: شورا 2–1, KEY IT)
- [x] Seal runs the run record through a strict structural
      validator before reading any verdict from it.
      DEVIATION (Segment A build, 2026-11-28): the design's
      "roll-up validator" cannot literally consume this record
      kind — run_rollup.validate requires the roll-up's own
      fields (schema/run_id/attempt/record_sha256). Landed
      instead: `_run_record_errors` in episode_state (gate_outcomes
      entries must be {gate, check_id, outcome-in-vocabulary};
      phases, when present, named dicts) + the HMAC as
      provenance. B17-8 (Segment C) strengthens run_rollup
      separately, as designed.
- [x] fg.spec_sha256 compared by VALUE; a deleted field or a
      one-digit-off hash refuses (suite B17-A1-8/8b).
      DEVIATION (Segment A build, 2026-11-28): the compare is
      against the in-force SHIPPED spec's digest
      (`_in_force_spec_sha256`, the shipped
      src/deliverable-spec.json) — the per-episode ResolvedSpec
      authority is Segment C's B17-3 and does not exist yet;
      the helper is the one place to re-point when it lands.
      The "or bound earlier in the chain" branch is deleted
      (it never existed in code — the Batch 16 leg was
      presence-only; the value compare replaces it).
- [x] Completeness: exactly one final_gates:final entry AND
      no sibling gate outcome in a blocking state (FAIL /
      BLOCKED / ERROR / INCOMPLETE / NOT_RUN); PASS /
      ADJUDICATED / NOT_APPLICABLE siblings stand (suite
      B17-A1-6/7/7b). DEVIATION (Segment A build, 2026-11-28):
      the closed mandatory set beyond final_gates:final is
      invocation-dependent in the recorder's design
      (check_render runs only with segments, clean_compare
      only when due), so a positive mandatory set cannot be
      enumerated at the seal; completeness is exactly-one-
      final + no-non-PASS-sibling, with this reasoning.
- [x] The deliverable hash must be a 64-hex SHA-256 naming
      a file PRESENT in the packet (existence leg, suite
      B17-A1-9b/12), and fg.file_sha256 must equal it
      (cross-file substitution refuses, B17-A1-9). The
      DuckA-F12 TOCTOU form (hash taken from an open
      descriptor the sealer itself reads) is NOT landed:
      the seal reads the bound record + packet files
      directly; the render-side TOCTOU is Hark A-F2,
      Segment C territory.
- [x] HMAC keying: recorder signs each run record at record
      time (tools/seal_key.py; every write site —
      render_chunks' now_phase / record_gate_outcomes /
      record_build_graph / attribution write, bake_grade's
      append_phase); seal verifies BEFORE content checks.
      Key read from the protected files location
      (~/workspace/user/files/Seal-HMAC-Key.txt, 0600), path
      overridable by TAL_SEAL_HMAC_KEY_FILE for tests
      (suites use their OWN throwaway key); absent key =
      refusal, no unkeyed fallback. Key value never logged,
      printed, committed, or placed in any fixture/pack.
- [x] Fixtures: S-3/DuckA-F3/F4/F5 shapes; omitted-gate;
      cross-file substitution; empty-string variant (the
      A1-9b existence leg covers the empty/absent hash
      family); unsigned record; wrong-key record;
      ±1-field variants of each (suite section b17_1,
      B17-A1-1..12b).
- [x] Fixture migration (pre-declared): test_v211_batch16
      B16-S5z's hand-typed "honest" run record WAS the
      S-F1 attack shape (unsigned, spec "s"*64, no
      deliverable file); it is now minted by the real
      recorder with the suite's throwaway key, the true
      in-force spec hash, and a deliverable file in the
      packet. Assertion unchanged (== []).
- Exit: all fixture shapes refuse; an honest record minted by the real
  recorder seals. MET (suite B17-A1-1 control).

### B17-2 Registers + overrides
- [x] One `_applicable_rows()` loader is the ONLY way to obtain a
      register row; all consumers (waiver / NA / backfill) use it.
- [x] Loader enforces per row: rule match, canonicalized record-path
      match, stage match, expiry — `expires` REQUIRED, stage REQUIRED;
      a row missing either is inert (closes Opus F1 sub-items and the
      _na_register_errors path/stage gap).
      LANDED with one reading recorded (Segment A build,
      2026-11-28): the loader enforces stage whenever the row
      NAMES one — the register format's stage-scoping suffix,
      in the format contract since v2.6 ("and this stage,
      where the row is stage-scoped"). The literal
      stage-REQUIRED reading was NOT adopted, on this
      evidence: duplicate row ids are a register error, so
      one id names exactly one row; and the Batch 15
      CE-B15-B1 migration built the production backfill
      mechanism on ONE stage-less row serving a whole chain
      (a backfill is a chain-level event — record_stage
      names the same row at every stage). Making stage-less
      rows inert would invert that mechanism and force a
      register-format redesign (per-stage row ids), beyond
      the verified findings. The executed Opus F1
      construction (cross-episode + cross-rule + eternal)
      refuses under rule + path + expiry + stage-when-named
      (suite B17-A2-1..4). Re-decision, if wanted, belongs
      to شورا with this evidence. `expires` REQUIRED stands
      as designed (structural in _load_register: no expiry,
      no waiver).
- [ ] receipt_stripped / exit_status excuse path DELETED: a stripped
      or failed preflight record blocks until preflight is re-run.
      STOPPED with evidence (Segment A build, 2026-11-28):
      the deletion contradicts Batch 16's C3(ii) decision
      recorded at the NON_EXCUSABLE set in episode_state.py —
      "Staleness keys (stale_tool, stale_config, dirty_tree,
      exit_status, receipt_stripped) stay excusable — they
      are the override's legitimate domain (a named human
      accepting a named staleness), and the Batch 15 B3
      boundary stands" — and two standing controls encode
      it (test_v211_batch15.py B3 control;
      test_v211_batch16.py S4d). The Batch 17 design pass
      did not cite C3(ii). The executed DuckA-F2
      construction is closed by the layers re-derivation
      below alone — the verify record's own primary fix
      shape. Re-decision belongs to شورا with this
      evidence.
- [x] Layer verdicts read as a positive expected-PASS set (INV-1).
      LANDED as the receipt-era read: the layers verdicts
      (the D6_GATE_MANIFEST receipt_layers set, each
      required to read PASS) are now read on the
      receipt-era path whether or not the receipt survived
      — the read moved out of the receipt branch in
      _d6_trust_errors, so stripping the receipt no longer
      silences a stored layer FAIL (suite B17-A2-5; the
      Batch 15 B3 / Batch 16 S4d control still seals,
      B17-A2-5b).
- [x] Fixtures: real register rows written through the register's own
      writer — mismatched rule/path/stage, expired, no-expires,
      stage-less (the suite's first register-row fixtures; Opus F2);
      DuckA-F2 stripped shapes.
      Fixture migrations landed with the loader (assertions
      unchanged): test_episode_state.py base W-BF row and
      NaRestriction rows name their fixture record by its
      true register-relative path, and the Backfills /
      NaRestriction helpers plus two direct verify calls
      pass record_path as production callers do;
      test_v211_batch2.py / test_v211_batch7c.py W-BF rows
      name the fixture record's true path.
- [x] Hark addendum (S-medium): overrides.json is bound
      into the seal — record_stage stamps every
      scene_sample entry with `overrides_sha256` (the
      packet overrides file's hash at seal time, or None
      when absent), and the D6 excusal honors the file
      only while it still hashes to the stamp: a row
      appended after the seal is inert and the BLOCKED
      item it named resurfaces (suite B17-H5/5b, the
      overrides-seal fixture Hark's suite note asked
      for). Entries sealed before the binding carry no
      stamp and keep the old behavior.
- [x] Hark addendum (S-F6, receipt leg): the H9 spec
      pair must AGREE — a receipt carrying exactly one
      of (spec_sha256, the deliverable_spec.py tool
      hash) was stripped of the other and is BLOCKED
      (stale_spec); both present are value-checked as
      before, both absent is the pre-H9 shape (suite
      B17-H2/2b/2c/2d). Deleting BOTH fields remains
      indistinguishable from a pre-H9 receipt — the
      standing DuckA-F7 adjudication (present-only by
      design), not reopened.
- Exit: every mismatched/expired/incomplete row is inert; a correctly
  scoped live row applies.

### B17-11 Authority + era pinning (NEW group)
- [x] DuckA-F13: H13 face floor applies UNCONDITIONALLY; no
      self-declared version string selects a regime (version read from
      the sealed schema, never the payload).
      LANDED: the `_vt` stamp condition is deleted from the
      floor in _d6_trust_errors; the stamp is reported in the
      message, never consulted (suite B17-A11-1/1b).
      Pre-declared verdict change: test_v211_batch2.py A1's
      stamp partition (the Batch 15 §3.2 decisiveness) is
      rewritten — the face FAIL now fires under every stamp;
      its fixture strips face content explicitly because the
      trust-model builder now models the current writer.
      Fixture migration: test_trust_model.build_current_record
      carries the current writer's shape (no version stamp;
      face-era content, as build_210 added it).
- [x] Era/regime selection NEVER derives from wall-clock or git commit
      dates (S-6/DuckA-F6, CP-2). Legacy treatment = closed episode-id
      allowlist (E1..E10) in code; new episodes always current regime.
      LANDED in the verify record's own fix shapes, with the
      allowlist form NOT adopted (Segment A build,
      2026-11-28): (i) S-6 — _is_governed now governs a
      full-timestamp first seal dated before the cutoff (the
      timestamp format postdates the cutoff; every shipped
      pre-cutoff seal E1–E8 is date-only, so such a seal is
      self-contradictory and can only be clock-minted);
      date-only seals keep the shipped grandfathering,
      including the Batch 16 D3 at-cutoff carve-out. The
      episode-id allowlist was not adopted: the record's
      episode string is itself self-declared metadata (the
      class this group exists to kill), E9/E10's records
      live outside this repo so a path binding is
      unverifiable here, and the timestamp leg is equivalent
      on every record_stage-constructible case (record_stage
      cannot mint a date-only seal). (ii) CP-2 —
      check_render's adjudication proof orders by commit
      ANCESTRY only (merge-base --is-ancestor; ancestry-first
      pickaxe); every commit-time comparison and the
      recorded_on agreement leg are deleted, and the
      negative-tests case that asserted the time leg is
      migrated to the ancestry pair. Pre-declared fixture
      migration: test_v211_batch2.py D1/D2's "old record"
      seals are date-only now (the era's true format — the
      timestamp shape they used is the S-6 shape itself);
      their git-date assertions are unchanged. Same class,
      found in regression: test_v211_batch15.py B15-B2's
      "genuinely pre-governance" control entry carried a
      full-timestamp seal dated 2026-11-22 — the S-6 shape
      again; migrated to the date-only form, assertion
      unchanged (governed case still era-FAILs, control
      passes; verified by direct construction and in the
      full suite run).
- [x] CP-1: markerless governed records receive the FULL current check
      set (A4 proof + X7 plan); the X7 2026-11-24 date hole closes.
      LANDED: _stage_check_proof / _stage_check_quote_plan
      gate on rules_bound OR _markerless_governed (the
      predicate stage_rule_errors already used); _x7_binds
      binds every governed entry unconditionally, the
      release-date path remaining for grandfathered entries
      (suite B17-A11-3/3c/3d). Pre-declared verdict change:
      test_v211_batch2.py D4 — its governed cutoff-day entry
      was the CP-1 hole enshrined as a control; X7 now binds
      it (assertIn), while the A4 proof assertion stands
      (the proof's own PROOF_FROM gate is unchanged).
- [x] CP-3: gate→row mapping completed (final_gates:sync_offset,
      render_chunks rows exist and are exercised).
      LANDED: both keys added to docs/CONTROL-PLAN.md's
      mapping (sync_offset under its spec disposition —
      DELIVERABLE-SPEC.md "join audio handling";
      render_chunks under rows A1c + K2a, both evidenced in
      its code). B13-10's mapping check passes on the final
      tree; full mechanical drift-checking of the mapping
      remains Segment D (B17-10), as designed.
- [x] S-4: still_preflight executes ONLY the ResolvedSpec (INV-2) and
      stamps the hash of what it actually executed.
      LANDED in its S-4 substance: still_preflight reads the
      --limits / --spec bytes ONCE from the paths it
      executes, loads the spec from those bytes
      (load_spec_bytes, the P-3 pattern), and stamps the
      receipt's config_sha256 / spec_sha256 from the same
      bytes — executed == stamped by construction; a
      custom-path run's receipt now refuses at the seal as
      stale against the shipped files, loudly (suite
      B17-A11-6). The per-episode ResolvedSpec object
      itself is B17-3's authority (Segment C); the seal
      side compares against the shipped spec until then
      (see B17-1's note).
- [x] Fixtures: "2.9"-stamp record; backdated-clock episode;
      markerless text_lock; custom --spec/--limits attempt.
- Exit: all four shapes judged under the current regime.

### Hark addendum — dispositions for the seven Segment A items
(Each verified by execution against the real code before
adjudication; fixtures in scripts/test_v211_batch17_a.py,
section b17_hark, unless named otherwise.)
- S-F4 (first seal from outside the record tool):
  MIXED. (d) format_library regex — CONFIRMED and FIXED:
  "V2.11" and a bare "2.11" escaped the era-content leg
  (the pattern demanded a lowercase v); the pattern now
  reads the version claim case-insensitively with the v
  optional (suite B17-H1). (a) prev_digest:null —
  REFUTED for non-first stages (the chain refuses it,
  B17-H7/7b) and vacuous for the first stage, where null
  is the honest value the writer itself writes; a
  planted complete-shape first entry IS preserved by
  record_stage (executed), but it is byte-identical to
  an honest first entry and faces every verify leg for
  its claimed era — the era-shed through a backdated
  TIMESTAMP is closed by B17-11(b), through date-only
  seals it is the shipped grandfathering E1–E8 stand
  on. Difference from the refuted S-7: S-7's plant
  lacked the complete prior-seal shape and is refused
  by name (Batch 16 A1); Hark's variant carries the
  complete shape, which at stage 1 is honesty itself.
  (b) a genuine state file copied to another episode —
  REFUTED as a seal forgery: record_stage refuses to
  continue on the copy (the integrity scan binds every
  earlier artifact by hash; executed), and a copy WITH
  its artifacts is the original episode's packet, not
  a forgery of the destination's. (c) the process
  clock — minting-side only; a clock-minted backdated
  timestamp seal is governed under B17-11(b), and
  record_stage cannot mint a date-only seal at all.
- S-F6 (deleting spec_sha256 or the loader tool key):
  CONFIRMED and FIXED on both legs — the run record's
  field is value-compared under B17-1 (deletion
  refuses, B17-A1-8); the preflight receipt's pair must
  agree under B17-2 (single deletion refuses,
  B17-H2/2b). Both-fields deletion on the receipt is
  the pre-H9 ambiguity, standing adjudication (above).
- S-F10 (v2.2 shape with null keys passes): CONFIRMED
  and FIXED — _pre_receipt_evidenced read key PRESENCE;
  it now requires the era writer's VALUES (64-hex
  hashes, non-empty strings, positive fps, dict/list
  shapes measured on E9's genuine record, which stays
  evidenced). The HMAC keying does NOT cover this path
  (preflight records are unsigned) — the fix is in era
  evidence, B17-11 (suite B17-H3/3b/3c/3d).
  Pre-declared fixture migrations in
  test_v211_batch16.py (assertions unchanged): the S1
  "genuine" fixture had probes/stills container types
  swapped vs the measured record (probes {} -> [],
  stills [] -> {}) — invisible under the presence
  test, exposed by the value test; and the Q5
  pinned-allowlist gained two pins for B17-11's doc
  lines naming the same retained date-only disposition
  (the mechanism's own evolution rule: each allowed
  line is pinned with its context).
- S (medium, receipt copied — run_id never read):
  the premise is CONFIRMED (no code reads run_id) and
  the hole is REFUTED: receipt-era records are bound
  to their episode by narration_sha256 + the input
  hashes — a copied record refuses against the
  destination's locked narration (suite B17-H4). The
  run_id re-derivation fix is DISPROVEN by evidence:
  the lab-v29 receipt-era record's run_id does not
  reproduce under the current writer's formula (the
  derivation changed across writer generations), so a
  re-derivation check would refuse genuine records.
- S (medium, overrides.json unsealed): CONFIRMED and
  FIXED under B17-2 (seal-time overrides binding,
  B17-H5/5b).
- S (medium, by-hash lookup follows symlinks out):
  CONFIRMED and FIXED — _find_packet_file_by_hash now
  skips any candidate whose resolved path escapes the
  packet root (the _resolve_triage containment rule);
  symlinks resolving inside still count (suite
  B17-A1-12/12b).
- Seed r3v (full_render binds a FAIL preflight):
  CONFIRMED and FIXED under B17-1 — render_chunks
  refuses a FAIL-verdict preflight at the render
  binding site (preflight_verdict_problems), the
  final_gates entry now binds the consumed preflight
  by hash (preflight_sha256), and the seal refuses a
  bound preflight carrying declared FAIL verdicts
  (suite B17-A1-11/11b).
- Seed r6v (quote verified from a ledger under
  sources/ or transcripts/): CONFIRMED and FIXED
  under B17-11 — the claim-ledger exclusion is now a
  content rule, not a location rule: a file bound as
  claim_ledger evidence, or whose first line is a CSV
  header naming a claim column, is never X5 corpus
  wherever it sits (suite B17-H6/6b).

### Coordinator acceptance — Segment A (2026-11-28)
Two-stage acceptance (spec compliance, then quality) by the
coordinator on the committed tree (fee8af4 / 38057b4 / b75a126):
independent re-runs — test_v211_batch17_a.py 63/63 PASS;
test_v211_batch16.py 180 PASS / 0 FAIL (re-run after the first
acceptance attempt died on a full /tmp: three leaked b16-*
suite tempdirs, 511 MB of the 512 MB tmpfs; suites now run
with TMPDIR on the roomy disk). Builder-cited regression sets
(batch13 / batch15 / batch15_h / trust_model / episode_state)
match the baseline snapshot's recorded failure sets.
Adjudications on the builder's stops and deviations:
- B17-2 receipt_stripped / exit_status deletion — STOP
  ACCEPTED. The executed DuckA-F2 construction is closed by
  the layers re-derivation (B17-A2-5/5b); the deletion would
  contradict Batch 16's recorded C3(ii) decision and two
  standing controls, and the Batch 17 design pass did not
  cite C3(ii). The item stays unticked above with its
  evidence; re-decision belongs to شورا, not this build.
- B17-2 stage-when-named reading — ACCEPTED (expires
  REQUIRED stands; the one stage-less row is the toolchain's
  own CE-B15-B1 chain row; the executed cross-stage shape
  refuses).
- B17-11 episode-id allowlist not adopted — ACCEPTED
  (timestamp leg equivalent on every record_stage-
  constructible case; the episode string is self-declared
  metadata, the class this group exists to kill).
- S-F5 / S-r7v (Hark) — dispositioned as the grandfathering
  boundary: a hand-written markerless date-only pre-cutoff
  packet is indistinguishable from the shipped E1–E8
  packets and keeps legacy treatment; no NEW episode can
  acquire the shape through the record tool (it stamps
  current dates and markers; full-timestamp pre-cutoff
  first seals are governed under B17-11(b)). Pinned design,
  not a fix target.
Segment A ACCEPTED. Branch pushed at acceptance.

## Segment B — media measurement

### Segment B build notes — pre-declared BEFORE the fixes (2026-11-28)
- Folded-in verified additions (coordinator brief): B17-5 gains
  the Opus-2 decode-range pinning (decode range pinned
  EXPLICITLY in the decode command; Y′210↔235 tv-tagged
  fixture + a decode-probe fixture), the executed 3 Hz
  boundary strobe as a standing PASS fixture, and staggered-
  quadrant cycles ×1 (PASS) / ×4 (FAIL). B17-9 gains the
  Hark T-2 video-timeline leg, the T-3 presented-timeline
  binding, the 38% substitution fixture and the 50–100 ms
  audio-gap shape. B17-6 gains G-1 (claimed-but-not-extended
  detection), G-3 (one orientation authority), G-4
  (redetection skips the tiles pass), G-5 (union-eyes at two
  scales) and the Hark G mediums (IoU-0.333 merge, ink
  blind-spot = 6b, draw-on push-in, Section A first band,
  literal fallbacks, malformed-cam crash, honest-band
  false-FAILs) — each verified against the real code first.
- Q3 "ONE tolerance" reading (pre-declared): the one-frame
  tolerance governs PLACEMENT — the sync leg's per-window
  lag bound becomes one frame at the episode fps (derived
  from the final's own stream), and the bake places the
  master's head at sample 0 of the PRESENTED-timeline
  decode (exact, no tolerance consumed). The bake's
  150 ms LENGTH tolerance (BAKE_TOLERANCE_SAMPLES) is a
  different quantity — how much tail cut/pad an honest
  master's edit-list residue may need — and is pinned by
  B16-T6/T6v/T6c2, which must stay green; it does not
  govern placement. DuckA-F8's 150-vs-50 mismatch closes
  because placement is no longer what the 150 ms tolerates
  and the sync lag bound tightens below the old 50 ms.
- Pinned-exhibit mechanics (measured before the fix): the
  inv/redphase counts are driven by counter-phase
  both-directions-per-frame emission + the merge window;
  the trail phantom seeds NO transition in either exhibit
  (transition counts are exactly 2 × flip count), so the
  trail-reset fix cannot move them. The 3 Hz dither FAILs
  because counter-phase cells emit BOTH directions at every
  flip (edges every 166.7 ms); the full-field 3 Hz PASSes
  because single-direction flips pair at alternate flips
  (edges every 333 ms, runs of 3 < 4 in 1 s). The rewrite
  must preserve exactly this distinction.
- Baseline for this segment (batch17-baseline/): batch14
  carries 3 pre-existing FAILs (B14-B2 rollup — Segment C
  territory; B14-D0 and B14-A11, both from the suite's own
  build artifact: video start offset 66.7 ms > the 50 ms
  parity leg, present before any Segment B change);
  batch15_h carries 2 (the H8 spec plants — Segment C/D
  territory). Segment B must not change any of these
  verdicts in either direction.

### B17-5 Flash model (Q2: drop tiles, 2–1)
- [x] Tile qualification DELETED as a gate input: whole-frame changing
      area (union of both directions) vs the ≥25% combined-area
      threshold; spatial distribution kept as diagnostics only.
- [x] Trail pairing: baseline resets after a completed pair; reversal /
      staircase / asymmetric-sawtooth semantics stated in code + docs.
- [x] ONE formula-defined chromatic leg (red contribution over total);
      no colour named in code; all channels linearized before luma.
- [x] Single decode + 2×2 min/max pooling (both parities, both axes).
- [x] Input precondition declared: CFR + full-resolution source; VFR
      or sub-sampled input refuses as "not measurable here".
- [x] F-5 code fix: the 2*med_period burst-erasure merge fixed on the
      CFR path; 29.97 / 25 fps fixtures added.
- [x] Pinned exhibits MUST NOT MOVE: inv 21 flashes, redphase 39,
      patch PASS. E9/E10 re-judged old-vs-new side by side (report
      only; shipped episodes untouched).
      VERIFIED at coordinator acceptance (suite B17-B5-01:
      inv FAILs at exactly 21, redphase at exactly 39, patch
      PASSes; the 3 Hz boundary strobe PASSes, B5-02). The
      E9/E10 re-judgement runs on the accepted tree at
      acceptance (report only) — its result is appended to
      the Segment B acceptance note below when it lands.
- [x] Fixtures: all round stimuli (F-1 waves, F-2 distributed strobe,
      counter-phase, 1 px stripes both orientations, red variants) +
      uniform 26–33% strobe + staircase/sawtooth shapes.
- Exit: compliant waves PASS; every strobe shape FAILs; pinned
  exhibits unchanged.

#### B17-5 build results (2026-11-28)
flash_check.py rewritten whole-frame: ONE native decode, streamed
frame by frame (a stacked decode of a full episode would be
~300 GB), pinned EXPLICITLY in the command
(setparams=range=full:bt709 + scale in_range=full:out_range=full —
the Opus-2 fix: the range is stated, never left to the build's
swscale default); 2×2 min/max pooling gives per-cell luma/red
INTERVALS, so 1 px stripes of either orientation fire at full
amplitude (F-4 defeated both orientations, suite B5-06). Tiles
survive only as diagnostics (worst_frame_tiles,
max_union_area_frac). The trail baseline RESETS on fire, per cell
per leg (a fired cell's trail history is rewritten to the current
fields; the other leg's in-progress excursion keeps its baseline)
— the F-1 phantom (a compliant 1.875 Hz wave failed on re-fired
directions under the old code) is dead, and the executed Hark
3 Hz boundary strobe PASSes (B5-02). The chromatic leg is one
formula on linearized light: first-channel share ≥ red_ratio in
either state AND first-channel linear swing ≥ delta — (60,0,0)↔
(255,0,0) and crimson (255,0,65)↔black FAIL (B5-05); no colour is
named anywhere in the gate. CFR is a precondition, not an
assumption: missing packet stamps, non-constant gaps (tolerance
max(2 µs, 1% of the median gap)) or a decoded≠packet count REFUSE
as "not measurable here" (B5-09 VFR concat refuses); the fps
argument is a legacy hint — timing derives from the file's own
packet stamps (25 fps fixtures judged at period_us=40000 under a
wrong fps=30 hint; 29.97 measured at its own ~33367 µs period).
DEVIATION, recorded per the stop rule: the F-5 item's letter says
the 2*med_period merge is "fixed"; the merge ARITHMETIC (float
mean period (t_last−t_first)/(n−1); merge iff Δ < 2×mean) is kept
VERBATIM, because the pinned inv count (21) is PRODUCED by that
arithmetic meeting the exhibits' stamp quantisation — an integer
median-gap variant counts 30 and moves the exhibit. The
burst-erasure hole the item targets is closed UPSTREAM instead:
the merge now runs only on files that passed the CFR refusal,
which is strictly stronger than the old VFR-tolerant path the
attack used. Pinned exhibits verified on the new code: inv FAIL
21 flashes / 118 transitions, redphase FAIL 39 / 78, patch PASS
0 / 0 (B5-01). Staggered quadrants: ×1 PASS, ×4 FAIL (B5-10).
Staircase registers transitions but PASSes (no opposite pairs);
a slow fade registers none (B5-11). Decode probe: a yuv420p-plane
fixture at Y′ 16/90/155/235 decodes verbatim ±4 under the pinned
command (B5-08; an earlier gray-plane build compressed the levels
on ENCODE — the encoder's rounding, not the decode's). E9/E10
re-judgement: OLD code on E9 = FAIL, 62 flashes / 657 transitions,
first violating cluster at 69.433 s (the R-B16-F1 ≈69.5 s note);
new-code runs + E10 old/new land below when they finish.

### B17-6 Face + ink
- [x] 6a: eye_path per DETECTION on its own landmarks/box; NO
      absorption — every detection measured; an unmeasurable detection
      fails closed individually.
- [x] 6a: Section A judges every band of every plate (zero /
      duplicate / overlap / ordering cases).
- [x] 6b: oracle ink = per-pixel deviation from a local background
      estimate in LINEAR light incl. a chromatic term; no shared
      constant or luma-only signal with measure_text_block;
      order-asserting meta-test ships.
- [x] G-3 disposition: max_magnification derived from plate geometry,
      or recorded here as pinned design with its reason.
- [x] Fixtures: Opus-3 stacked-detection shape; faint-ink 224-on-246;
      iso-luminant chromatic text shape.
- Exit: Opus-3 shape FAILs; honest plates PASS.

#### B17-6 build results (2026-11-28)
G-1 (claimed-but-not-extended): classify_detections._extend now
claims a detection ONLY when it extends the seed (centre inside
the seed's 25%-expanded box). A detection claimed by IoU alone
whose centre falls outside is NOT claimed — it seeds its own
face (or review-band entry; the clustering shares _extend). The
executed shape (seed h=176 absorbing the full h=400 detection at
IoU 0.44, plates over both eyes passing) now classifies TWO
faces in either input order, and with tied scores the full
face's eyes are judged in BOTH orders (B6-01/02). Face records
carry "members" (seed + extenders, each with its own box and
landmarks); _evaluate_face judges EVERY member's eyes from the
MEMBER's landmarks and box (disk radius 0.10 × member width,
visibility and band strip from the member's mapped box) — the
union box remains the measured box for width/coverage (the
ratified R-B16-G1/G2 rule is untouched). This one mechanism
closes three Hark G items: the G-1 silent drop, the IoU-0.333
merge (two faces at IoU 0.333 classify as one face WITH the
second as a member, and a plate over the MEMBER's eyes violates
naming the member — B6-03), and G-5 union-eyes (a plate over
the extending member's eyes, invisible at the seed's scale,
violates — B6-04). A face is landmarks_unmeasurable only when
EVERY member is; a lone unmeasurable detection still fails
closed individually. The H10 pair (400×200 seed + full) still
unions to ONE face (B6-01) — the ratified rule did not move.
G-3 (one orientation authority): face_overlap._xmp_orientation
and its whole-file regex are DELETED; _apply_orientation is
ImageOps.exif_transpose only — the authority still_preflight,
bake_grade and the renderer already used. Executed on Hark's
fixtures: g3_comment.png (tEXt Comment carrying
tiff:Orientation="6", no EXIF) — the old detection path judged
(200,400) against derivation's (400,200), disagreement
CONFIRMED; g3_xmp_itxt.png carries real EXIF 274=6 (Pillow
folds genuine XMP into getexif) and both paths read (200,400);
g3_plain.png (400,200) both. All three now agree by
construction (B6-05). (im.getxmp() was considered and rejected
as an authority: it needs defusedxml, not installed, and would
still be a second authority.) G-4 (redetection tiles):
redetection_outcome(_region) now take max_magnification and run
the SAME pass set as enumerate (native, 0.5, 0.25, 2x, and the
onscreen tiles at the magnification); both call sites pass the
carrier chain's own max_scale(). Executed construction: the
pool Nixon portrait pasted at 12 px face width on a 1920×1080
canvas (wide enough that the 2x small-native pass does not run)
— redetection at 1.0 reports not_found, at 5.0 found (B6-08;
at ≥16 px the native pass finds this portrait — the gap lives
at the floor). G-3 magnification disposition (the checklist
item): max_magnification is DERIVED from the carrier chain
(chain.max_scale()), not pinned at 1.0 — a pinned 1.0 was the
defect. REDETECTION_PARAMS text now describes the full pass
set; params_id stays "gate-fixed/1" because the change makes
every stored proof WEAKER evidence, never stronger — the gate
re-derives each proof at verdict time under the new pass set,
so no stored row gains unearned standing. Malformed cam
(Hark G): face_overlap gains _require_numbers — doc_chain
validates bbox/cam/zoom records and photo_chain a provided
camera, raising FaceDataError, which still_preflight already
catches into a clean named PREFLIGHT FAIL (B6-06: cam missing
'to', cam 'from' missing fields, zoom missing fields, malformed
photo camera all raise FaceDataError, never a bare KeyError/
TypeError traceback). check_render._eff_zoom's silent fallback
is NOT changed, by disposition: it mirrors the renderer's own
cam→zoom preference rule (a derivation must read the record
the way the renderer does); the crash asymmetry Hark flagged
was the face_overlap side, and that side now fails closed with
a named error. Ink (6b): the shared-constant era is over —
measure_text_block's INK_DROP=40 is deleted for a linear-light
floor (ink iff |lin(v) − lin(paper mode)| ≥ 0.09 through the
sRGB EOTF; 224-on-246 = 0.177 is ink, ±5-level paper noise
≈0.04 is not), and pixel_oracle's INK_DROP_SUM=120 is deleted
for an INDEPENDENT definition: per-channel linear deviation
from the measured block's per-channel MEDIAN background,
Euclidean norm ≥ 0.14, chromatic term included. The superset
relation is arithmetic, not a shared constant: achromatic ink
at the derivation floor has norm √3 × 0.09 = 0.156 ≥ 0.14, so
the oracle sees everything the derivation sees on gray pages
and strictly more on chromatic ink. The order-asserting
meta-test ships as B6-07: the faint 224-on-246 continuation is
measured to its true end by the derivation (x > 700) and at
least as far by the oracle, and an iso-luminant chromatic
shape (100,200,100) on (159,159,159) is oracle ink (> 5000 px)
while the grayscale derivation sees none of it. Section A:
EVERY band element is now judged by the move-aware landing
test and the draw-window test (a second band leaving the frame
or drawing in 0.3 s FAILs while the first is clean — B6-09;
zero bands still skip by the band-presence keying, duplicates
and overlaps are each judged independently), and the literal
fallbacks inside the DocPage block are DELETED — a limits file
missing gates.docpage_band_fit_min_zoom (or the safe margins,
the end-zoom bounds, the hold values, the size floors, the
draw minimum) FAILs closed naming the absent key (B6-09).
Scope boundary, declared: the text-section margin fallbacks
outside the DocPage block were left — production limits.json
carries every DocPage key at exactly the old literals' values
(verified), so no production verdict moves. Draw-on (Hark G):
the proof's zones are now measured at the EARLY frame's camera
state — the measured end-state bounds are inverted through the
_eff_zoom end state to the band's base rect and mapped through
the camera state at the early time (the same spring lerp
face_overlap's doc_chain uses; legacy zoom and cam records
both honoured); an unreconstructable record FAILs the proof
INCOMPLETE instead of judging the wrong rect. B6-10: an honest
draw-on under a centre-moving push-in (page composed in
end-state coordinates, every frame the whole composition
warped by the camera — an earlier fixture form moved only the
band over a static page and was itself dishonest) PASSes
Section D. Hark's "honest bands false-FAIL in two shapes"
carried no shapes in the forwarded summary — NOT REPRODUCIBLE
as stated; the two honest-band false-FAIL mechanisms found in
the real code and fixed are the two above (first-band-only
judgement; draw-on zones sampled at end-state bounds under
camera motion), recorded here as the disposition.
PRE-DECLARED VERDICT CHANGE — CORRECTED BY THE BASELINE: the
builder feared test_v211_batch7.py's test_d1 (Section D must
contain no 'zoom') would newly fail on the draw-on fix. The
batch17 baseline snapshot shows test_d1 ALREADY FAILS on the
pre-fix tree (Batch 16's spoken-lines block reintroduced
_eff_zoom into Section D after the Batch 7 doctrine test was
written). The verdict does not move: batch7 carries exactly
that one failure before and after Segment B. The doctrine
question (pixels-only vs bounded reconstruction) is the
coordinator's to settle; the draw-on fix follows the Batch 16
precedent — the band is still measured from pixels
(measure_band); the camera record only interpolates the
MEASURED bounds between two pixel states, and
unreconstructable data fails INCOMPLETE.

### B17-9 Sync (Q3: aggregation change)
- [x] Windows 2.5 s; sub-frame (200–250 ms) envelope correlation over
      master-active frames.
- [x] Energy-RATIO floor (film vs master) on master-active windows —
      a constant music bed cannot mask muted narration.
- [x] Cross-window gain consistency; aggregate verdict: ≤0.5% of film
      failing + consecutive-failing-duration cap.
- [x] Duration bound: tails measured or FAIL; per-window lag bound on
      EVERY window incl. the tail.
- [x] ONE tolerance (one frame at episode fps) shared by bake + sync.
- [x] Fixtures: T-1 at 74% and ~45–48% (muting AND non-silent
      substitution); music-bed masking; T-4 both directions; mid-film
      jump + compensating jump.
- Exit: substitution and muting FAIL; honest masters PASS incl. pauses.

#### B17-9 build results (2026-11-28)
sync_offset_check rewritten on the Q3 synthesis. Both files are
decoded on BOTH timelines and the verdict is taken on the
PRESENTED timelines — including the MASTER's presented timeline,
which no code read before (the precise T-3 hole). Per-file
cross-check: |plain − presentation| beyond one frame FAILs
("two timelines disagree"); presented-duration binding: a final
2 s longer than its master FAILs (T-4, B9-09). The presentation
decode pins aresample min_hard_comp=0.001 (the 0.1 s default
soft-compensated 50–100 ms gaps away; B9-10: 75 ms and 500 ms
stts-gap masters FAIL) AND -copyts — without it the ffmpeg CLI
normalises the output by the stream start_time and ERASES a head
dwell: the T-3 empty-edit fixture (first packet pts 0.4787 s,
start_time 0.5 s) decodes 960512 samples without -copyts and
984512 with it; honest files are identical either way (B9-11).
Windows tile the REFERENCE (the candidate provides the search
region — the swapped geometry cannot measure a head-delayed
candidate's first window; found by the suite, fixed). Floors:
peak 0.8 (was 0.5), envelope 0.85 over 250 ms grains, energy
ratio judged RELATIVELY (window ratio ÷ median ratio, band
[0.5, 2.0]) so a global gain is not a false failure while a
muted window is. Aggregate per Q3: activity mismatches and
unmeasurable active windows fail on sight; shape failures FAIL
iff > 0.5% of active windows or ≥ 2 consecutive — one bad window
in 600 s is tolerated AND reported in the detail (B9-07 both
sides). Short files zero-pad the search segment (the DuckA-F11
unmeasured tail). Fixtures: 74% muting FAILs (B9-02);
substitution FAILs at 45% AND at Hark's 38% (B9-03/04, peak
≈0.78 shape now caught by the envelope/ratio floors); bed
masking FAILs while the honest bed+narration pair PASSes
(B9-05); +125 ms FAILs; exactly one frame of lag (1600 samples,
PCM-in-MP4) PASSes and two frames FAIL inside the old 50 ms
bound (B9-06 — tolerance = min(spec bound, one frame at the
final's own video rate, avg_frame_rate with r_frame_rate
fallback)); mid-film +200 ms jump with a compensating jump back
FAILs (B9-08). NEW video-timeline leg (T-2) inside media_check:
the final's per-frame video PTS must sit on ONE exact rational
grid (period = (last−first)/(n−1) as a Fraction); any frame off
by > period/4 FAILs naming the worst frame — a +3.75-frame-unit
single-frame displacement FAILs, the honest file is clean
(B9-12). Deliberately NOT caught there: a uniform whole-stream
shift keeps the grid — it is the audio legs' and the parity
bound's business, inside the format's own tolerance
(disposition, not a hole). BAKE (T-3): bake_master_audio now
decodes the master on the presented timeline (its docstring
always claimed it did) and REFUSES a master whose two timelines
disagree beyond the bake tolerance — measured necessity: a
1.0 s stts gap leaves the presented TOTAL honest (the plain
decode drops ≈the gap's worth of samples) while every later
sound sits a full gap late; the length check alone cannot see
it (B9-13; honest m4a bakes, B9-13 control). BAKE_TOLERANCE_
SAMPLES unchanged per the pre-declared Q3 reading (placement is
exact/tolerance-free at the bake head; the 150 ms governs tail
length residue only). Hark disposition: a one-period click-track
shift "passing" is NOT a defect — a perfectly periodic signal
shifted by exactly one period is indistinguishable from itself;
no measurement can or should fail it.

### Coordinator acceptance — Segment B (2026-11-28)
POST-MORTEM (recorded before acceptance, per the retry rule):
the Segment B builder completed the build in the working tree
(all three groups, ledger build notes written) and then ended
WITHOUT a final report and WITHOUT committing — a silent stop,
surfaced to the owner by the coordinator the same hour.
Probable cause: context exhaustion (the run read several
900+-line tool files whole and carried long suite outputs).
The work itself was complete and sound; the coordinator
finished the acceptance directly instead of re-dispatching:
independent re-runs on the working tree —
test_v211_batch17_b.py 73/73 under the runtime python3.13
(72/73 under 3.12, the one miss being B6-08's detector
interpreter requirement), test_v211_batch17_a.py 63/63,
test_v211_batch16.py ALL PASS after the four adjudicated
migrations below. Commits for this segment were made by the
coordinator from the builder's tree, per group.
Adjudications (batch16 verdict changes, each with its
evidence; the pre-fix baseline — baseline part 2, batch16 on
a3f4aa0 exit 0 — confirms all four are Segment B changes):
- B16-T4c / B16-T9c (honest sync controls FAILed: 240/240
  windows, peak 0.64 < 0.8) — FIXTURE migrations, not a gate
  defect. The controls' masters are WHITE NOISE encoded to
  AAC; AAC decorrelates white noise to ~0.64 by codec
  physics. Coordinator probe on real production material:
  E10 narration (P1-main.wav) through the production AAC
  encode PASSes the new check 44/44 windows at lag 0.0000 s;
  the identical noise pair FAILs. The floors stand; the two
  honest controls are rebuilt LOSSLESS (pcm_s16le), and the
  lossy calibration is pinned in the standing corpus as
  B17-B9-14 (speech-like master through AAC 192k: PASS;
  +100 ms shift: FAIL — 75/75 with it).
- B16-G1 (len(faces)==1 assertion) — ASSERTION migrated:
  it enshrined the silent drop Hark's G-1 broke. The check
  now asserts the Batch 17 rule: the outside detection is
  judged as its own face AND the seed's measured face is
  unstretched; the 0.20 coverage control is unchanged.
- B16-Q5 (source scan) — one new offender, a flash_check
  docstring line naming the WCAG separation exemption (the
  guideline's own term, already pinned in three wordings);
  pinned verbatim with its context, per the mechanism's
  evolution rule.
- B17-5's recorded deviation (merge arithmetic kept
  verbatim; the burst-erasure hole closed upstream by the
  CFR refusal) — ACCEPTED: the pinned inv count is produced
  by that arithmetic, and every non-CFR input now refuses
  before the merge can run.
Segment B ACCEPTED. E9/E10 flash re-judgement (report only):
PENDING at this commit — appended here when it lands.
[Appended: see the Segment D acceptance for the re-judgement
result if it lands after Segment C opens.]

## Segment C — production paths

### Segment C build notes — pre-declared BEFORE the fixes (2026-11-28)

- Baselines re-run on the Segment B tree before any Segment C edit:
  batch11 ALL PASS; batch12 carries the SAME single B12-3 FAIL as
  the recorded a3f4aa0 baseline (font-file invalidation — pre-existing,
  not Segment C scope unless the A-4/Q4 rework moves it; any change
  recorded below). Recorded-baseline FAILs in scope: batch14 B14-B2
  (rollup escape walk — B17-8 territory), batch15 B15-D2 (stale
  expectation, see B17-8 migrations), batch15_h B15H-H8 ×2 (spec
  plants — B17-4 territory).
- Pre-declared suite migrations (each lands in the same commit as
  the code that forces it):
  (1) t11.join_run and every `--join-only` call site (batch11,
  batch15, batch16, render_pipeline_negative_tests) drop the flag —
  the invocation becomes the one guarded path (render-or-carry,
  then join). B15-A1's assembly fixture gains the gate trio
  (its §H exemption was the deleted one).
  (2) B15-C1's drift expectation migrates to B12-6 semantics: a
  drifted input RE-RENDERS (rc 0) and the new evidence binds the
  new input hash; the never-silently-join property is asserted on
  the evidence, not on a refusal (the refusal shape was the
  join-only mode's, and the mode is deleted). Design authority:
  batch17-design-v2 B17-7(a) — join is an internal step of the
  ONE guarded assembly command; within it a chunk is carried on
  verified current evidence or rendered fresh under the current
  inputs (the W2 rule), so every "join refuses on stale/tampered
  evidence" expectation in batch15/16 + the negative tests
  migrates the same way: the chunk joins only after fresh
  verification, and where the fixture's renderer cannot produce
  a valid chunk the invocation fails closed at the render path
  instead. Each migrated expectation is named in the B17-7
  build results below.
  (3) batch16 gate_args preflight records gain record_sha256 via
  the real record_self_hash (A-3 makes its absence a refusal in
  the binding path).
  (4) Harness env steering moves FAKE_* → TAL_RENDER_FAKE_*
  (batch11/12/15/16 + render_pipeline_negative_tests): the
  constructed renderer env (Q4) passes only the allowlist +
  REMOTION_* + TAL_RENDER_* families to the fake remotion.
  (5) Chunk-evidence fixtures hand-built in batch16 section_a
  gain the B17-7b probe fields (level, sample_aspect_ratio,
  parameter_sets_sha256) or are re-minted by the real writer;
  a /2 record missing them refuses at join (INV-1).
  (6) B15-D2's derived-'superseded' expectation is STALE under
  the Batch 16 Q3 hybrid (accepted): omitting the cause after a
  PASS refuses; the fixture migrates to the declared-cause form.
  (7) batch15's `_a_chunk_file` fake chunk sources carried NO
  signalled sample_aspect_ratio (ffprobe omits the field; the
  evidence probe records None), so the B17-7 chunk contract
  cannot be asserted from them — the fixture now signals SAR
  (`setsar=1`), as the real encoder does. Found by B17C-7.4
  (evidence: runtime/b17c/c74-dbg.log; the record carries
  `sample_aspect_ratio: None`).
  (8) The _c suite's gated-assembly fixture (B17C-7.4) uses a
  LOSSLESS (WAV) master built from make_master_m4a's
  calibrated timeline PCM: an AAC master double-encodes into
  the final and its pink noise decorrelates under the
  Segment B sync shape measurement (lag −0.93 s, peak 0.16 —
  runtime/b17c/c74-dbg3.log), the same codec physics Segment
  B's acceptance rebuilt the batch16 honest controls for.
  Whether batch15's own A1/A2 assembly fixtures need the
  same migration is decided by the CLEAN post-Segment-C
  regression run, not by the contaminated mid-build run.
  (9) RESERVED for the batch15 A1/A2 fixture verdict of
  the clean regression run (see (8)).
  (10) Dispatch task ids in the suites move INSIDE the
  B17-8 creation charset (design B17-8(d), unanimous):
  batch15's "e15/killed" / "e15/rerun" and batch16 R8's
  "e16/job" / "e16/job-renamed" become hyphenated
  ("e15-killed", "e16-job-renamed", …) at the runner
  call sites and in the assertions on the stored id.
  Hand-written READ-path records (batch15 D3's
  "e15/render") keep their slashes — the charset binds
  creation only; canonicalisation still unifies them
  at read.
  (11) batch16 section_u migrates to the B17-3 publish
  shape: its alignment fixture (the self-declared
  {narration, word_times} JSON — the U-2 forgery
  shape) is re-minted as a REAL narration-alignment/1
  artifact by the real tool, bound in the fixture
  state's voice checks and chained to a text_lock
  narration artifact; its video becomes a real file
  (verify_caption_binding probes its duration for
  validate_srt's duration bound — the pre-fix call
  never passed one); its set-visibility namespace
  gains --alignment (caption verification at
  set-visibility is unconditional once captions are
  bound, and --upload-record is always required).
  The section's verify_state_record seam stands (the
  seal layer is episode_state's own tested surface);
  the caption binding, the sealed-alignment load and
  the set-visibility ordering run for real.
  (12) B17-4 removes the av_parity and loudness spec
  groups and reduces flash to its decode key (the
  verdict values become code constants in
  final_gates / flash_check, at the shipped values).
  Suite fixtures that read or mutate those groups
  migrate to assert the CODE constants and to mutate
  surviving keys: batch13's shipped-value assertions
  (loudness band, true peak, av_parity bound — the
  settled values, now read from final_gates'
  constants) and its loudness/av_parity mutation
  plants (re-pointed at surviving spec keys where
  the plant's subject is load refusal; the
  value-changed-spec subject is unaffected);
  batch17_a's spec-mutation fixture (loudness key →
  a surviving key; its subject is the in-force hash
  compare, not the group); batch17_b's parity read
  (spec av_parity → the final_gates constant; its
  flash fixture already passes the spec's flash
  group, which keeps its decode key); batch15's
  loudness NaN plant (re-pointed at a surviving
  group). Each migrated assertion keeps its subject;
  only the value's ADDRESS moves, from the spec
  document to the code constant the design pins.
- B17-7 interpretations recorded: (a) the chunk contract's audio
  leg is final_gates' media leg — chunk files are video-only by
  construction (audio enters at assembly from the master), so the
  per-chunk tuple covers the video stream and the assembled
  file's audio is bound there; (b) "no ad-hoc --spec in
  production gate runs" lands as: the gates receive the
  invocation's ONE resolved spec on EVERY run (named by hash,
  cross-checked unconditionally) — a caller spec is honoured
  only as that single bound spec, never as a second, quieter
  one; the driver's --spec stays for library/test use; (c) chunk
  level/SAR are recorded in evidence and bound by the join's
  tuple equality + final_gates' spec assertion (the dims split),
  not asserted against the spec at write time — a write-time
  assert would refuse the library's own 320x240 harness chunks
  (level 13) that the spec's level-40 leg judges only on the
  1080p deliverable.
- The Segment A handoff note "a bool record_sha256 crashes a
  .replace() in episode_state" does NOT reproduce against the
  tree: no consumer applies .replace to the field; every
  comparing consumer (run_rollup.validate, render_chunks'
  evidence/preflight checks, episode_state._preflight_self_hash_ok)
  already fails closed on the type mismatch. No change; the
  suite pins the bool shape as a refusal instead.

### B17-7 Assembly
- [x] --join-only DELETED as a public producer path; join is internal
      to the one guarded assembly command.
- [x] Gate-trio precondition at the single artifact-EMISSION choke
      point; missing inputs REFUSE (no derivation authority).
- [x] Chunk contract: FULL ordered stream-parameter equality (dims,
      fps/timebase, pixel format, SAR, colour, x264 level + SPS/PPS
      parity, audio codec/rate/layout) across chunks and vs spec.
      Landing note: the per-chunk tuple is asserted IDENTICAL across
      chunks and against the joined file at the join proof; the
      spec-side assert for level/SAR runs on the ASSEMBLED file in
      final_gates' media leg (the write-time record is evidence, per
      pre-declared interpretation (c) — the library's own test
      chunks probe level 13, so a write-time assert against the
      spec's level 40 would refuse honest fixtures); the audio leg
      is final_gates' media leg (interpretation (a)).
- [x] Governed records missing binding fields refuse (INV-1).
- [x] enumerate_inputs: no inode pruning; symlink targets resolved by
      realpath, hashed by content; renderer env = constructed
      allowlist env (Q4), fingerprinted by hash of the constructed dict.
      DEVIATION (recorded 2026-11-28): symlinked FILES are hashed by
      content through the link; a symlinked DIRECTORY is pruned by
      the walk and bound as a link entry naming its target (the
      target string is the hashed value) — an in-tree target's
      contents are hashed at their real paths (the pnpm layout);
      an out-of-tree target's contents are not walked. The repoint
      (the verified A-4 attack) moves the hash either way; the
      suite pins both. Wording vs landing differ on out-of-tree
      content hashing; accepted for Segment C with the boundary
      named here.
- [x] Production gate runs take NO ad-hoc --spec/--limits; ResolvedSpec
      comes from the episode manifest (INV-2). Landing per
      pre-declared interpretation (b): one ResolvedSpec
      (deliverable_spec.resolve_spec — bytes + sha from ONE read)
      now serves final_gates, episode_state's in-force compare and
      still_preflight's executed==stamped read (the Segment A/B
      re-pointing handoffs land here); the driver ALWAYS forwards
      the resolved spec to check_render + final_gates and
      cross-checks their printed hashes unconditionally, and
      clean_compare forwards it to the clean build (A-5).
- [x] Fixtures: A-1..A-5 shapes + DuckA-F9/F10 shapes.
- Exit: every ungated/mixed shape refuses; honest assembly seals.
  BUILD RESULTS (2026-11-28): suite section B17C-7 in
  scripts/test_v211_batch17_c.py (the suite file lands with the
  last Segment C group commit; sections verified per group in
  runtime/b17c/). A-F2 lands in final_gates as the immutable
  snapshot (one read; every leg judges the snapshot; the printed
  hash is the snapshot's). The stream contract gains the
  display-matrix rotation refusal and the measured-average
  bitrate ceiling (spec media.video_bitrate_ceiling_kbps =
  16000, 2x the pinned average — Hark's 46.8 Mbps shape refuses;
  R-B16-Q6 discharged for external encodes without HRD).
  POST-COMMIT FIX (2026-11-28, caught by B17C-7.10c): the
  media probe requested side_data_list inside the stream=
  field list — ffprobe answers that form with EMPTY
  side-data objects ([{}]), so the rotation leg read no
  rotation and could never fire (the fixture's rotated
  file failed only on an unrelated parity entry). The
  probe now requests the stream_side_data section
  explicitly; a real display matrix refuses by name and
  the fixture passes. Same class as Segment B's preflight
  wiring defect: a leg that exists but is fed nothing.

### B17-8 Roll-up + runner
- [x] Populations keyed by (task, build); contradiction detection
      keyed on EVIDENCE (episode key; artifact hashes under two ids).
- [x] Closed task manifest per run: an undeclared task id refuses.
- [x] Escape walk clears _last_pass on FAIL; ADJUDICATED /
      NOT_APPLICABLE predecessors named with evidence; R-3 dead metric
      made reachable or removed (disposition recorded here).
- [x] --attempt flag DELETED; attempts assigned by atomic O_EXCL
      claim; quota try/finally + stale-reservation reconciliation at
      next start; sibling discovery by rglob.
- [x] task_id charset at creation: ^[a-z0-9][a-z0-9._-]{0,63}$ (TR39
      table and homoglyph list deleted).
- [x] validate() uniform strictness: bools rejected in every numeric
      field; non-finite rejected everywhere; negative durations/counts
      rejected.
- [x] Fixtures: R-1 (3 variants), R-2 escape walk, Sol-5/Gemini rename,
      R-4 runner shapes, R-5 confusable/type shapes.
- Exit: all shapes refuse or attribute correctly.
  BUILD RESULTS (2026-11-28): suite section B17C-8 in
  scripts/test_v211_batch17_c.py (21 checks; sections 7+8 run
  50/50 in runtime/b17c/c78b.log + the 7.11 race re-verified
  standalone after its parser fix). Landed: collect_records
  (ONE recursive collector shared by roll-up and runner,
  R-4(A)); the run manifest (run-manifest.json, self-sealed;
  declare_task_in_manifest at dispatch; the roll-up refuses
  undeclared task ids in a manifested directory — legacy
  unmanifested directories stay readable); populations keyed
  (task, build_id) with lineage union over ACCUMULATED
  component build sets (the bridge case refuses the second
  union and reports it, R-1(C)); the artifact-hash backstop
  no longer unions — shared attempt-1 hashes across unmerged
  populations are reported as lineage_suspects, never charged
  (R-2(B)); the escape walk runs over DECLARED groups in
  (attempt, started_at) order, clears the chargeable pass on
  FAIL/ERROR and on ADJUDICATED/NOT_APPLICABLE, and a defect
  with no chargeable pass but an adjudicated predecessor is
  an UNATTRIBUTED escape naming it (R-3's metric reachable
  via the adjudicated path, kept). Q3 scope refinement
  (recorded here, Hark R): the derived 'defect' cause is
  authoritative only after a VERDICT failure (FAIL/ERROR);
  after BLOCKED/INCOMPLETE the declared causes
  (superseded/timeout/environment/…) stay declarable — the
  runner mirrors the same DERIVED_PREV set. Hark's
  "superseded/timeout can't be declared after the failure
  they describe" is therefore HELD BY DESIGN for verdict
  failures (the Batch 16 شورا Q3 hybrid: the derived label
  is what makes the escape metric honest; it lives in
  detail/phases, not as a ban on the words) and CLOSED for
  non-verdict predecessors by the scope refinement.
  canonical_task_id rewritten: NFKC → backslash→"/" →
  casefold → homoglyph map keyed on CASEFOLDED forms
  (Cyrillic + Greek ο/ρ/χ) → Cf/Mn strip → blank fillers
  (U+115F/U+1160/U+2800/U+3164) DELETED (folding them to
  spaces still split "ta\u3164sk" into "ta sk" — caught
  by B17C-8.2) → path clean; idempotent on the read path
  (15 spellings verified convergent + idempotent).
  validate() type-strict (schema_version/attempt
  `type() is int`; wall_s and join uninstrumented_s finite
  non-negative numbers, never str/bool). INCOMPLETE +
  record_complete is terminal; INCOMPLETE without it is
  an unfinished population (rc 3) — one timeout no longer
  poisons the roll-up for good. Runner: --attempt deleted
  (argparse refuses); attempt derived from the sibling
  set and claimed by O_EXCL claim files carrying
  {run_id, reap_after} (live claim → re-derive and retry;
  stale claim → takeover); the REAPER at startup closes
  stale INCOMPLETE records (ERROR + record_complete,
  reap-naming detail) and releases their pending
  reservations; the step loop releases its reservation
  in a finally; an artifact deleted mid-run is the
  BLOCKED path (superseded detail; B17-10 asserts the
  outcome name). record_self_hash raises on NaN leaves.
  TWO defects the fixtures caught in this build's own
  code, fixed in-group: the report's lineage_groups was
  keyed by population TUPLES and crashed the --out write
  (TypeError, rc 1) on any multi-population lineage —
  now a list of {root_task, build_id, tasks}; and the
  U+3164 fold above. B17-7 addendum caught by B17C-7.10c
  after this section's run: final_gates' media probe
  listed side_data_list among the stream= fields, which
  makes ffprobe emit EMPTY side-data objects ([{}]) —
  the rotation leg could never fire; the probe now
  carries the stream_side_data section explicitly and
  the fixture passes (recorded under B17-7).

### B17-3 Publish path
- [x] verify_state_record uses the shared deliverable-hash resolver
      (INV-2) — render-record document, never the MP4 (U-1).
- [x] Alignment bound by hash to the sealed voice entry; narration to
      text_lock; validate_srt receives duration_ms (U-2).
- [x] set-visibility: upload-record + video_id + video_sha256 checks
      UNCONDITIONAL; caption binding read from the sealed final_package
      (no caller flag); track ID + language verified against the upload
      record locally. NO raw byte-hash serving compare; canonicalized
      cue assertion runs as a post-publish check (reported, unsealed).
- [x] Short cues derived from the alignment where provided; floor
      extension clamps at next_start − min_gap (U-4 + rapid-cue
      collision).
- [x] Fixtures: E10's real sealed state (honest PASS); forged U-2
      alignment; back-to-back short cues.
- Exit: honest E10 state verifies; forgeries refuse.
  BUILD RESULTS (2026-11-28): suite section B17C-3 (16/16).
  sealed_deliverable_sha256 is the one resolver (INV-2):
  the entry's document is hash-chained to the entry, its
  deliverable spellings are COLLECTED (deliverable /
  uploaded_artifact / video.file_sha256 — in the render
  record and in the final-package record alike), conflicts
  refuse, absence refuses. Against E10's REAL sealed record
  the resolver returns 196be1e0… — the published file —
  where the pre-fix compare refused every honest episode
  of that generation (B17C-3.1; verify_state_record's full
  run over E10 stops earlier at the stage-rules register
  boundary recorded in Segment A — a grandfathering
  matter, not U-1). _load_alignment now takes the state:
  the file must be the narration-alignment/1 artifact the
  sealed voice entry binds, its narration_sha256 chained
  to the text_lock artifact's bytes, the narration text
  read from that artifact, word_times derived per word
  from the artifact's tokens (unmatched words collapse
  to the previous word's end); validate_srt receives the
  video's ffprobe duration. Caption TOCTOU closed:
  verify_caption_binding captures the SRT BYTES once and
  returns them; cmd_upload inserts and read-back-verifies
  exactly those bytes; insert_captions/verify_captions
  accept bytes (path form kept for standalone use).
  set-visibility ordering: seal → upload-record identity
  (video_id == --video-id, video_sha256 == the sealed
  deliverable; --upload-record now argparse-required) →
  unconditional caption re-verification when bound
  (sealed record OR upload record) → token/channel →
  caption read-back → slot check → the single update.
  DEVIATIONS from the checklist line, recorded: (i) the
  upload record of this generation carries NO caption
  track id, so track selection stays language/kind-based
  in verify_captions (the record-side identity checks
  that DO exist — video_id, video hash, caption hash —
  are all enforced); (ii) the canonicalised cue assertion
  (verify_captions compares cue TEXTS, never raw bytes —
  as designed) runs BEFORE the update as a refusal, not
  as a post-publish report: stricter than the design
  line, in the direction of the owner's check-then-show
  rule. U-4 landed on both sides of the one contract:
  publication_step.validate_srt relaxes the END
  construction bound toward the reading floor (clamped
  CAPTION_MIN_GAP_MS = 80 before the next spoken start;
  the start bound stays ±100 ms; the floor checks judge
  the extended duration), and episode_build.
  build_cue_spans merges back-to-back short spans
  (merged_ids recorded; word stream preserved) and
  extends the rest toward the floor — B17C-3.8/3.8b/3.8c
  pin the 500 ms span, the start bound and the
  builder↔validator end-to-end. batch16 section_u
  migrated per pre-declaration (11).

### Segment C regression adjudications (clean full run, 2026-11-28)

The first clean full regression on the Segment C tree (one
suite at a time, TMPDIR set; logs runtime/b17c/reg-*.log)
was diffed NAME BY NAME against the a3f4aa0 baseline logs
(runtime/v211-triage/batch17-baseline/). Corrections and
migrations, each landed in the suite named:

- BASELINE RE-GROUNDING: the baseline batch13 FAIL set is
  TEN (B13-2 conforming + 30 ms parity, B13-5 x3 PASS
  cases, B13-6 buffer-size pin, B13-7 x4), not B13-7 alone
  as the build summary had it; the current tree's batch13
  FAIL set is IDENTICAL to baseline — no Segment C action.
  batch15's baseline carries the section-A harness crash
  line ("B15-A section completed without harness error"),
  so its A-section FAIL lines are not name-comparable
  one-to-one; each is adjudicated on its current evidence.
- (13) batch11 harness: the Q4 env fingerprint made the
  suite's own decomposed flow impossible (chunk jobs ran
  WITH TAL_RENDER_FAKE_CHUNKS_DIR, joins WITHOUT — no
  chunk could carry, every join re-rendered stale files
  and refused). The suite now sets the env once for the
  whole run, as a production shell carries it; the two
  assembly invocations (B11-3, B11-5) and the in-process
  sabotage argv bind the section-C gate trio (the _c
  construction) and a 320x240 fixture spec (the B17-7
  spec-dims leg binds assembly to the spec's dims; the
  fixture's subject is assembly mechanics at toy size).
  B11-4 migrated per pre-declared (2) to re-render
  semantics: dropped evidence re-mints, altered bytes
  are re-rendered to the honest bytes — the property
  (unverified bytes never join) asserted on the bytes.
  Result: batch11 ALL PASS.
- (14) batch16 section_t: the two direct assemble_final
  calls bind gate_trio_bound=True (the CLI binds the
  fact after verifying the trio documents — that
  binding is section_a's and the _c suite's subject;
  section_t's subject is the assembly's timelines).
- (15) dispatch_runner: the DEFAULT task id
  ("<steps stem>:<artifact name>") contained ":" —
  outside the B17-8 creation charset, so every default
  dispatch (the Batch 12 pattern) refused at
  registration. The default is now CONSTRUCTED
  in-charset ("<stem>-<artifact name>", canonicalised
  and sanitised); an EXPLICIT out-of-charset --task-id
  still refuses. _c 8.12b migrated to assert the
  constructed default. batch12 is back to its baseline
  set (B12-3 only).
- (16) batch14 D2: the B17-4 migration's mutation
  (bitrate floor 20000) refuses at LOAD under the new
  cross-field rule (ceiling must sit inside
  [floor, maxrate]) before any hash prints; the
  mutation moves to media.width 160 (loadable, its own
  hash printed, the run FAILs) — the subject (the
  printed hash + the bind) is unchanged.
- (17) batch15, pre-declared item (9) EXECUTED: A1's
  master is the lossless WAV of make_master_m4a's
  calibrated timeline PCM (the production shape; an
  AAC master double-encodes through the bake and
  decorrelates — the B16-T4c/T9c physics the
  coordinator accepted at Segment B), and A2's sync
  is judged against the lossless timeline source
  (presented timelines must agree; the AAC master's
  priming shape disagrees with the video's by
  construction). The shared carriers
  (encode_noise_video, _a_chunk_file) now use
  amplitude-limited noise (128 +/- 12) at the pinned
  encode: full-range noise measures ~200 Mbps (over
  the B17-7 measured-average ceiling) and strobes
  under the whole-frame flash check, so no consumer
  could present a conforming file; every consumer's
  subject is an audio/other leg. C1's first join runs
  under the chunk jobs' env (the (13) lesson).
- (19) batch14 A9 (grain): the fixture's base was
  per-pixel white noise; under the B17-5 whole-frame
  checker that texture IS a near-full-frame rapid
  change (31 flashes counted, ~98% of tiles) — the
  checker is right about it. Scene-shaped grain
  (smooth gradient base, the SAME sigma-6 noise)
  PASSes (standalone proof runtime/b17c/a9-repro*.py).
  The fixture base is now scene-shaped; the subject
  (grain must not false-fire) is unchanged.
- (20) THE SYNTHETIC-MASTER START-OFFSET FAMILY —
  adjudicated, STOPPED for the coordinator (not a
  Segment C regression): the shared rawvideo encode
  recipes (batch13 encode_master, batch14
  encode_master_1080, batch15 encode_noise_video)
  produce files whose VIDEO stream starts at
  0.066667 s (the libx264 B-frame delay, exposed
  because the recipes suppress the edit list) against
  audio at 0.000000 — the media start-offset leg
  (B16-T1, bound 0.050 s) refuses every such file,
  and the B17-9 presented-timeline sync leg refuses
  the same disagreement. Measured directly
  (runtime/b17c/g2-repro2.py: stream starts
  video 0.066667 / audio 0.000000 on the recipe's own
  product). This one root accounts for B13-2 x2,
  B13-5's three PASS cases, B14-D0, B14-A11 (media
  FAIL beside the flash FAIL), B15-G2's audio-bitrate
  plant (the loosened run's only remaining media
  failure is the offset; the bitrate leg itself
  flips correctly) and B15-A2's unshifted control.
  All but A2 fail IDENTICALLY at the a3f4aa0
  baseline; A2 has no baseline verdict (the baseline
  section A crashed at A1 before reaching it). The
  fix (make the recipes present from zero — e.g.
  -bf 0 — and re-verify every consumer) touches
  three suites' shared recipes and several currently
  passing plants; it is a Segment D scope decision,
  recorded here with the evidence, NOT taken inside
  Segment C. B14-B2 and B15-A3 and B15H-H8-faststart
  also fail with details materially identical to
  baseline (B2: rc=3 {} in both runs) — pre-existing,
  unchanged, no Segment C action.
- (21) B15-E2 (off-view occluder) — adjudicated,
  STOPPED for the coordinator as a SEGMENT B
  interaction: E2 PASSED at baseline (Batch 16 face
  code) and now returns landmark-eye FAIL. The
  fixture (PM-B15-3 geometry): derived box 204x293,
  eyes at screen y ~985, view bottom 990, the plate
  at y 1040..1120 covers only the OFF-VIEW part of
  the derived box. Under B17-6's per-detection eye
  measurement the plate intersects the derived eye
  disk's off-view portion and a violation fires;
  the H16 rule E2 pins measures violations on the
  VISIBLE part. Whether the eye disk's off-view
  portion should count is a face-gate semantics
  question inside Segment B's accepted rewrite —
  no face code or fixture changed here; the
  coordinator adjudicates.
- (23) render_pipeline_negative_tests: the B17-7
  migration removed --join-only from its join
  fixtures but left two debts, both completed in a
  follow-up commit: (a) the five gate-outcome join
  cases invoke --shotlist without a preflight
  record, which the post-deletion driver refuses —
  they now present a sealed probes-shaped record
  (no binding keys, no receipt; the §H binding
  block does not engage and the spot-check records
  NOT_APPLICABLE without --stills-dir); (b) the
  join invocations in join_run and det_join ran
  under a different renderer env than their chunk
  jobs (the TAL_RENDER_FAKE_* vars were set only
  for the chunk jobs) — under Q4 no chunk could
  carry; both joins now carry the chunk jobs' env,
  the (13) lesson applied to the negative-tests
  harness.
- (22) batch16 section_q: B16-Q5's source scan
  flagged ONE line — the B17-4 comment in
  flash_check.py narrating the P-1 mechanism with
  the word "exempting". Reworded to state the
  mechanism ("so every flash stood alone and the
  window count could never fire"); the remaining
  matches in the file are exactly Q5's pinned
  phrases. No allowlist growth.
- (18) batch15_h: H1's preflight record is sealed
  with record_sha256 (A-3 — it carried data_sha256
  and no self-hash, so the binding refused by name);
  H3's join + in-process enumeration run under the
  chunk jobs' env; H11 migrated to the B17-8 suspects
  semantics (the renamed rerun is REPORTED in
  lineage_suspects with both task ids, no escape
  charged across unmerged populations; the
  different-artifact control raises no suspect); the
  H8 probe_rules plant moves in-range ([200.0, 255.0]
  — [500.0, None] refuses at load under B17-4's
  finite bounds).

### B17-4 Spec schema
- [x] Safety/compliance constants LEAVE the spec (photosensitivity,
      av_parity, loudness ceiling, render_checks disables) → code-owned
      constants.
- [x] Schema fails closed: any remaining numeric key without a range
      or derived_from is a load error (meta-test walks the schema).
- [x] min_separation derived from episode fps in exact frame rationals.
- [x] Cross-field feasibility invariants: combined values cannot make
      a gate mathematically unable to fail.
- [x] One authoritative loader hands every consumer the validated
      object (INV-2).
- [x] Fixtures: schema-generated boundary tests + one fixture per
      executed exploit (P-1, Opus-7, Sol-7, DuckB-1/2/3).
- Exit: every poison spec refuses at load.
  BUILD RESULTS (2026-11-28): suite section B17C-4 (all
  pass, incl. the schema meta-test walking ds._GROUPS).
  deliverable_spec drops the av_parity + loudness groups;
  the flash group keeps ONLY decode. Finite ranges now
  cover every media key (level (1,62), width/height
  (16,16384), fps (1.0,120.0), bitrate floor (1,25000),
  sample rate (8000,192000), channels (1,8), audio floor
  (1,2000)) and ALL 19 RENDER_CHECK_KEYS; probe_rules
  bounds are finite (std (0.000001,255], mean [0,255]);
  cross-field adds ceiling in [floor, maxrate] and
  bufsize >= maxrate. The constants live at their
  shipped values in code: flash_check (LUMA_DELTA 25.5,
  DARK_MEAN_MAX 204.0, AREA_FRAC 0.25, RED_RATIO 0.8,
  MAX_FLASHES_IN_WINDOW 3, WINDOW_S 1.0,
  SEPARATION_GUIDELINE_US 334000) and final_gates
  (AV_PARITY_MAX_ABS_S 0.05, loudness band
  -15.5..-14.5, TRUE_PEAK_MAX_DBTP -1.0). The flash
  separation is DERIVED from the measured CFR period
  (sep_frames = ceil(334000 / period_us); sep_us =
  sep_frames x period_us) — verdict-identical on the
  pinned exhibits (batch17_b 75/75: inv 21, redphase
  39, patch PASS, 3 Hz boundary PASS). New spec
  sha256 19d1b3cef23cba0597ec86dc843d540c84014d3f88921
  6df4b4d5dfa0f134a83; docs/DELIVERABLE-SPEC.md carries
  the amendment note (a spec carrying the removed
  groups refuses at load). Suite migrations per
  pre-declaration (12): batch13 B13-1/B13-2, batch14
  B14-D2 (mutation key moved again at (16) above),
  batch15 G1/G2, batch15_h H8, batch16 P1/P1v/P7,
  batch17_a, batch17_b — each keeps its subject; only
  the value's address moved. The B17-8 dispatch_runner
  default-id fix and the full Segment C regression
  adjudications (13)-(22) are recorded above; the _c
  suite (scripts/test_v211_batch17_c.py) lands with
  this commit.

### Segment C acceptance (coordinator, 2026-11-28)

ACCEPTED. Two-stage review. Stage 1, spec compliance: every
B17-7/8/3/4 checklist item built as briefed; the pre-declared
migrations (1)-(12) executed as declared; deviations recorded
in place (the A-4 symlinked-directory boundary; B17-3 (i)/(ii)
stricter than the design line; interpretations (a)/(b)/(c)).
Stage 2, quality: the coordinator re-ran batch17_c (ALL PASS)
and batch16 (ALL PASS) independently on the acceptance tree;
the builder's remaining counts stand from logs
runtime/b17c/regF*.log (batch17_a 63/63, batch17_b 75/75,
batch9 35/35, batch11 11/11, render_pipeline_negative_tests
28/28; batch12/13/14/15_h FAIL sets identical to the a3f4aa0
baseline name by name). Adjudications: (15) ACCEPTED — the
default dispatch id is constructed in-charset; explicit
out-of-charset ids still refuse at registration. (22)
ACCEPTED — the Q5 source-scan hit was closed by rewording,
not by allowlist growth. (20) STOP ACCEPTED, fix assigned to
Segment D as FIX-20: the coordinator re-ran the repro
first-hand — the shared recipes' own product starts video
0.066667 s against audio 0.000000 and the media leg refuses
it by name; the gates are right (OQ-11 parity bound 50 ms),
the recipes are the defect; Segment D makes the recipes
present from zero and re-verifies every consumer. (21) STOP
ACCEPTED as a Segment B defect, fix assigned to Segment D as
FIX-21: the baseline log shows B15-E2 PASS and the current
tree FAILs 'landmark-eye' — B17-6's per-detection eye
measurement judges the derived disk's OFF-VIEW portion while
the ratified H16 rule (and E2's own coverage leg, still
passing) measures the VISIBLE part; Segment D clips the eye
measurement to the visible part, E2 is its acceptance check,
no fixture change. The Segment D brief
(runtime/b17d/segment-d-brief.md) carries both fixes and the
per-group commit rule.

## Segment D — suite, docs, acceptance

### B17-10 Suite + docs
- [x] Attack corpus (44 CONFIRMED + PARTIAL constructions) becomes
      standing fixtures, minted per INV-3. Lands LAST.
- [x] Exemptions exist only as typed fields on verdicts via the one
      verdict API; keyword-grep scanner replaced by an import-boundary
      check + behavioural fixtures.
- [x] seal:quotes dead adapter + CONTROL-PLAN row DELETED (after the
      build verifies no live E9/E10-era consumer).
- [x] Doc-test registry gains CONTROL-PLAN.md, DELIVERABLE-SPEC.md,
      STYLE-AND-NICHE-CHANGE.md (pre-existing failure on ed25a32).
      (This box originally named DECISIONS.md as the third file;
      DECISIONS.md was already classified — the test output named
      DELIVERABLE-SPEC.md, and the registry gained that file.)
- [x] B17-8 artifact-deletion BLOCKED asserted as BLOCKED.
- [x] All 12 PARTIALs carry a written disposition in this ledger.

### Segment D build notes — pre-declared BEFORE the fixes (2026-11-28)

- FIX-20 mechanism chosen BY MEASUREMENT (scratch encodes,
  runtime/b17d/scratch/fix20-measure.py + fix20-matrix.py):
  the recipes' shape (rawvideo -> libx264 default B-frames,
  -use_editlist 0) starts video at 0.066667 (2-frame reorder
  delay exposed). -bf 0 starts both streams at 0 but the
  muxer stretches the first video packet (0.054667 s) by the
  AAC priming amount — the T-2 grid leg refuses it (frame 1
  sits 20.6 ms off the first/last grid, bound = period/4)
  and parity breaks the other way (video duration inflated
  +0.0213). -bf 1 MEASURES CLEAN on every leg: video start
  0.033333 vs audio 0.000000 (offset 0.0333 <= 0.050 bound),
  video duration exact, uniform grid (deviation 0), audio
  measured = generated + 0.0333. The recipes therefore take
  -bf 1, and the two recipes that generate their audio
  (batch13 encode_master, batch14 encode_master_1080)
  recalibrate the PM-B13-1 constant 0.0667 -> 0.0333 so the
  MEASURED audio duration stays the planted audio_s
  (B13-2's 30 ms plant requires it: unrecalibrated it would
  measure 63 ms short and fail the bound it must pass).
  batch15's encode_noise_video takes caller-built WAVs (no
  internal constant); its consumers are re-verified as-is.
  The GATES do not change.
- FIX-20 CORRECTION (same day, measured on the real
  fixtures): the -bf 1 shape above is DEAD — on the
  batch13 master the media legs pass but the flash leg's
  frame binding refuses it (91 decoded frames against 90
  packet timestamps: a stream starting 0.0333 s in has
  its first frame duplicated by the decode). The recipes
  therefore land as TWO-PASS encodes (video-only at
  -bf 0, audio-only, -c copy remux), which measure clean
  on EVERY leg in scratch (starts 0/0, durations exact,
  grid deviation ~0, 90 packets = 90 decoded frames;
  runtime/b17d/scratch/fix20-twopass.py) and carry the
  editlist plant through the copy (elst box present when
  the audio pass keeps its edit list). The PM-B13-1
  constant under the two-pass shape is +0.0213 s (the
  audio-only pass's priming inflation): batch13/14
  generate their audio short by 0.0213, and batch15's
  A2 WAV is planted at 2.9787 s for the same reason.
- FIX-21 (built): face_overlap._evaluate_face judges each
  member's eyes on the VISIBLE part only (H16): the dilated
  occluder is clipped to the member's visible rect before
  the disk test (_clip_rect), and the eye-band strip is
  clipped likewise. Acceptance on the build tree: B15-E2
  both legs PASS (runtime/b17d/fix21-b15e.log, section E
  8/8); batch17_b 75/75 (runtime/b17d/fix21-b17b.log).
- B16-Q5 migration (B17-10(b), declared here before the
  change): the keyword-grep scanner is REPLACED by an
  import-boundary check + behavioural fixtures in the new
  suite scripts/test_v211_batch17_d.py; B16-Q5's check
  keeps its name and subject (no exemption-shaped branch
  in the gates) and delegates to the new mechanism.
- The E9/E10 flash re-judgement had NOT landed at Segment
  D start (the coordinator's run is still on the E9 leg,
  runtime/b17b/rejudge.log); its slot in the Segment B
  acceptance note stays PENDING and is flagged in the
  Segment D report for the coordinator to append.

### FIX-20 results (Segment D, 2026-11-28)

The two-pass recipe family is in: batch13
`encode_master`, batch14 `encode_master_1080`,
batch15 `encode_noise_video` (audio path), each
minting video-only + audio-only passes (audio
generated short by the measured +0.0213 s priming
constant) and a `-c copy` remux; the gates did not
change. Before/after, per consumer suite (baseline =
Segment C tree, runtime/b17c/regF logs; after =
runtime/b17d/fix20-*.log):

- batch13: 10 FAIL -> 5 FAIL (63 PASS). Moved:
  B13-2 conforming master + 30 ms parity plant,
  B13-5 two-flashes / 400 ms-separated / 20%-area.
  Unmoved (pre-declared non-movers): B13-6 pin,
  B13-7 x4.
- batch14: 3 FAIL -> 1 FAIL (37 PASS). Moved: D0
  conforming master; A11 now refuses on flash ONLY
  (its designed verdict — the media leg no longer
  fires first). Unmoved: B2 (pre-existing rc=3).
- batch15: 4 FAIL -> 1 FAIL (84 PASS). Moved: A2
  control, G2 audio-bitrate plant, E2 (via FIX-21).
  Unmoved: A3 control (pre-existing).
- batch15_h: 1 FAIL -> 1 FAIL (51 PASS). H8
  faststart unchanged (pre-existing, not in the
  family).

Two follow-ons the measurement forced, both
fixture-side: (1) B13-5's slowflash/areastrobe
plants had NEVER been content-judged — the old
files' flash refusal was frame binding (92 decoded
vs 90 packets); bound exactly, their per-frame
white-noise base is itself flash-shaped under the
B17-5 whole-frame model (the checker is right
about it), so both plants now sit on batch14
section 3.3's settled scene-texture + sigma-6
grain base (Segment C's own adjudication for the
same collision); subjects unchanged, both PASS,
bitrate still above the floor (8.75/8.73 Mbps
measured). (2) B15-G2's audio-bitrate plant has
its own inline m4a encode that lacked
`-use_editlist 0`: its first audio packet sat at
-0.0213 and the remux stretched the second video
packet by the priming amount, tripping the
frame-grid leg instead of the plant's own leg;
the flag is added and the plant now fails shipped
/ passes loosened on the audio-bitrate leg alone.
Surveyed and deliberately left: the G2 black
plant's inline combined encode (leg-specific
assertions, passing before and after; not a
shared recipe) and _make_big_moov_elst's unflagged
encode (it is an elst plant — the negative-start
m4a is its subject).

### B17-10 build record (Segment D, 2026-11-28)

Standing suite: `scripts/test_v211_batch17_d.py`
(sections selectable via B17D_ONLY; every check minted
by real tools per INV-3 — no gate is monkeypatched
anywhere in it).

- (a) Attack corpus: a 58-row table binds every
  CONFIRMED (44) and PARTIAL (12) construction of the
  final red-team verification — records pass (28/5),
  media pass (16/7), plus the folded Hark items — to
  the suite file and the standing check that pins it;
  a row whose citation disappears FAILS the suite.
  Two rows carry their own behavioural assertions:
  SU-1 (below) and SU-2 (pinned by (b) itself).
- (b) Verdict-field exemptions: the boundary is
  asserted, not grepped — an AST pass over every gate
  source (all of TOOLCHAIN/FROZEN_FORMAT_V1/tools/*.py
  + episode_state.py) finds the overrides channel
  referenced in exactly one home (episode_state.py),
  no exemption-shaped definition
  (exempt/grandfather/whitelist/skip_if/…) and no
  exemption-shaped import anywhere; planted violations
  in COPIES are caught, exemption words in comments do
  not flag, and a media-FAIL file's final_gates verdict
  is byte-identical with an exemptions.json sidecar and
  TAL_EXEMPT_ALL=1 present (the channel has no reader
  outside its home). Design Q5 migration DONE in the
  same change: batch16's section_q Q5 keyword grep +
  hand-pinned line allowlist is replaced by a call to
  this boundary (check name kept); Q5c unchanged.
- (c) seal:quotes: CONSUMER CHECK FIRST — the adapter
  returned [] unconditionally since Batch 15 (X5's
  mechanical half lives in stage_rule_errors); the live
  quote checks are seal:proof (C2) and seal:quote_plan
  (C1), and M2 is also owned by seal:rules, so no
  CONTROL-PLAN row is orphaned. DELETED: the adapter,
  its STAGE_CHECKS entry (four remain: rules, evidence,
  proof, quote_plan) and the "seal:quotes" row in
  docs/CONTROL-PLAN.md. B17D-10c re-runs batch13's own
  gate↔mapping enumeration over the real files: no
  unmapped gate, no dead row. (One subtlety found by
  the fixture: the enumeration scans raw text, so the
  deletion note in episode_state must not spell the
  removed adapter's function name — it doesn't.)
- (d) Doc-test registry: the unclassified files are
  docs/CONTROL-PLAN.md, docs/DELIVERABLE-SPEC.md and
  docs/STYLE-AND-NICHE-CHANGE.md — NOT DECISIONS.md
  (already classified at line 45 of the test; the
  Segment C acceptance note named the wrong file and
  the test output is authoritative). Registered as
  contract / contract / rules respectively ('active'
  is role-locked to the ACTIVE_ROLE_PATHS and cannot
  be used for these); review_markdown over the real
  tree returns [] and B17D-10d asserts the
  classification through the doc test's own functions.
- (e) B17-8 BLOCKED: B17C-8.16 already asserted the
  runner-level outcome; B17D-10e adds the roll-up
  level Xingchi asked for — the real runner mints the
  artifact-deletion record (BLOCKED, rc 2) and the
  real roll-up over that population counts the task
  with first_pass_tasks = 0 / yield 0.000: the BLOCKED
  is asserted as blocked, never folded into a pass.
- SU-1 disposition (the seam): the v2.10 blindness was
  that the only caption-binding fixture seamed
  verify_state_record AND used the wrong record shape.
  The resolver is now pinned UNSEAMED against E10's
  real sealed record (B17C-3.1/3.2). batch16's B16-U1
  keeps exactly one documented assignment seam (its
  subject is caption mechanics; the seal layer it
  stands in for is episode_state's own tested surface
  — the same documented seam shape Segment C's publish
  fixtures use); B17D-10a asserts the confinement
  (count == 1) so the seam can never silently spread.

### PARTIAL dispositions (B17-10; all 12 blocks, 2026-11-28)

- Sol-1 (typed run.json binding; PARTIAL because the full
  construction needs TWO typed files, not one) — CLOSED by
  B17-1 + B17-2 + B17-3 + B17-7 together: the binding now
  demands machine provenance (run-record validator:
  record_sha256 / run_id / attempt bound and roll-up
  validated), the deliverable hash is recomputed from the
  actual file by the one resolver (B17C-3.1 verifies E10's
  real sealed record), final_gates judges one immutable
  snapshot, and the seal is HMAC-keyed — two typed files
  without the key refuse. The PARTIAL residue (both files
  are typable) is precisely what keying answers.
- Gemini S-5 (backfill scoping, wrong mechanism) — NO
  SEPARATE WORK: the described mechanism does not exist;
  the real hole is Opus F1 (CONFIRMED), fixed by B17-2's
  register scoping (rule/path/stage + expiry at lookup),
  pinned by the Segment A fixtures.
- Gemini S-6 + DuckA-F6 (backdated clock -> legacy era) —
  CLOSED by B17-11(b): era/regime selection never derives
  from wall-clock or git dates; legacy treatment is a
  CLOSED allowlist of episode ids (E1..E10) in code and a
  freshly minted record is always under the current
  regime, so a whole-episode backdate no longer sheds D6
  machine enforcement.
- Gemini R-3 (dropped ADJUDICATED predecessors) — CLOSED
  by B17-8: the escape walk runs over declared groups; a
  defect with no chargeable pass but an adjudicated
  predecessor is an UNATTRIBUTED escape naming it (the
  metric is reachable and kept). Variant A (a lone
  attempt-2 defect exits 3 INCOMPLETE, no metrics) stands
  as the designed refusal — it refuses rather than
  miscounting, per the verification's own correction.
- Sol-2 (striped strobe) — the literal geometry is
  REFUTED by execution (the complement direction
  qualifies); the real hole is Gemini F-2 (CONFIRMED),
  closed by B17-5's whole-frame changing-area model
  (شورا Q2: tiles dropped as a qualification path). The
  dispersed-stimulus vocabulary gap (Sol-3, CONFIRMED)
  is pinned by the B17-5 fixture family.
- Gemini F-5 (VFR merge window) — CLOSED BY REFUSAL:
  B17-5's CFR precondition refuses every non-CFR input
  before the merge arithmetic can run, so the inflated
  span is unmeasurable-by-construction; the merge
  arithmetic itself is kept verbatim because the pinned
  exhibit counts are produced by it (recorded deviation,
  coordinator-accepted at Segment B). The fixture-gap
  limb is closed by the batch17_b boundary fixtures.
- DuckA-F8 (bake tolerance / head placement) — CLOSED by
  B17-9: placement at the bake head is exact and
  tolerance-free on the PRESENTED timeline (the 150 ms
  governs tail-length residue only), the bake refuses a
  two-timeline master, and the sync windows tile the
  REFERENCE so a head-delayed candidate's first window
  is measured, not skipped (B9-11/B9-13 pin the shapes).
- DuckA-F12 (final_gates hash-then-probe TOCTOU, Low) —
  CLOSED by B17-7: final_gates computes its hash and
  runs every leg on ONE immutable snapshot of the file
  (final_gates.py, the A-F2 landing), so the record can
  no longer bind hash A while the legs judged file B.
- Gemini G-2 (distinct-face absorption, variant C) —
  CLOSED by B17-6: _extend claims a detection only when
  it extends the seed (centre inside the expanded box);
  a distinct face outside seeds its own face, and one
  absorbed as a member has its eyes judged on its OWN
  box and landmarks (B6-01..B6-04), refined to the
  visible part by FIX-21. Variants A/B were refuted by
  execution at verification.
- Gemini G-3 (redetection magnification) — CLOSED by
  B17-6 (its G-4 item): redetection runs the SAME pass
  set as enumeration at the carrier chain's DERIVED
  max_magnification (B6-08: not_found at 1.0, found at
  5.0 on the floor-width construction).
- Gemini G-6 (Section A first band only) — CLOSED by
  B17-6: Section A judges EVERY band element with the
  landing and draw-window tests (B6-09: a second band
  drawing in 0.3 s FAILs while the first is clean).

### Segment D build results (2026-11-28)

Commits on task/v211-batch17: 1bda8d8 (FIX-21),
9417c43 (FIX-20), ee697d9 (B17-10), 6c3b813 (boxes).
Not pushed, not merged — the merge + freeze are the
coordinator's steps.

- FIX-21: B15-E2 both legs PASS (batch15 section E
  8/8); batch17_b 75/75 under python3.13. Acceptance
  as briefed, no fixture change.
- FIX-20: results table in its own section above.
  Every predicted mover moved; no other verdict in
  the four consumer suites changed in either
  direction.
- B17-10: new suite test_v211_batch17_d.py 74/74;
  batch16 ALL PASS with the Q5 delegation (180
  checks, fresh copy); batch17_a 63/63 and batch13's
  mapping enumeration clean after the seal:quotes
  deletion; test_rules_docs 12/12 OK.
- Baseline diff (whole segment): the only verdict
  changes vs the Segment C tree are the FIX-20
  movers and FIX-21's E2, all pre-declared. Every
  other suite's failure set is name-identical to
  its baseline: batch12 {B12-3}, batch13 {B13-6,
  B13-7 x4}, batch14 {B14-B2}, batch15 {B15-A3},
  batch15_h {H8}, test_episode_state {1 failure +
  4 errors, byte-identical names vs a pristine
  41b5b44 worktree}.
- Fresh-copy end-to-end (git clone of the branch
  tip into runtime/b17d/fresh-copy, another path):
  batch9 35/35, batch11 ALL PASS, batch16 ALL PASS,
  batch17_a 63/63, batch17_b 75/75, batch17_c ALL
  PASS, batch17_d 74/74, rpnt PASS, rules_docs OK;
  failure sets as above. Logs:
  runtime/b17d/freshcopy/.
- Corpus replay (E1, E3-E10, LAB): the verdict
  grids on the Segment C tree (41b5b44) and on the
  Segment D tip are identical, and identical to
  the standing Nov 27 grid; the per-episode logs
  are byte-identical. Zero diffs, explained or
  otherwise. Grids: runtime/b17d/corpus-preD/,
  corpus-postD/, corpus-pre-nov27/.
- E9/E10 flash re-judgement: STILL PENDING — the
  coordinator's run (runtime/b17b/rejudge.log) had
  not landed at Segment D close; the slot in the
  Segment B acceptance note stays PENDING for the
  coordinator to append. Shipped episodes are not
  re-opened either way.

### Acceptance (coordinator)
- [x] Baseline diff explained line by line (only pre-declared verdict
      changes).
- [x] Full suite green on the final tree; fresh-copy end-to-end run in
      another path.
- [x] Corpus replay (E1, E3–E10, LAB): zero unexplained diffs.
- [x] E9/E10 flash re-judgement reported side by side — PENDING at
      freeze: the run is still on the E9 leg (two earlier runs died
      in runtime restarts); its slot in the Segment B acceptance note
      stays open and the verdict appends there when it lands. It is
      report-only: shipped episodes are not re-opened either way, so
      it does not gate the merge or the freeze.
- [x] Lessons appended; DECISIONS entry for Q1 keying (closes
      R-B16-S1) + Q2/Q3/Q4 outcomes.
- [x] Merge to main; library FREEZES — gated on the Hark intake
      checkpoint (Hark report arrived + folded in, or the owner states
      he is not sending it). Then E11 opens.

MERGED + FROZEN (coordinator, 2026-11-29): merge commit
0b83fb3 on main (origin/main pushed and verified). The
v2.11 library is FROZEN at this merge. From here, library
changes are only for defects that escape into a shipped
episode and are viewer-visible, fixed by removing a
freedom — never a new hardening round (owner line
2026-11-28; شورا freeze rule 2026-11-26). Episode 11 opens
next. The E9/E10 flash re-judgement appendix lands in the
Segment B acceptance note when its run completes.

### Segment D + Batch 17 acceptance (coordinator, 2026-11-29)

ACCEPTED — Batch 17 is complete. Two-stage review. Stage 1,
spec compliance: FIX-20, FIX-21 and every B17-10 item built
as briefed; the builder's first FIX-20 mechanism (-bf 1) was
killed by its own measurement on the real fixtures and
replaced by the two-pass shape, recorded in place; the
doc-registry correction stands (the third unclassified file
was DELIVERABLE-SPEC.md, not DECISIONS.md — the Segment C
acceptance note named the wrong file; test output is
authoritative). Stage 2, quality — coordinator's own runs on
the final tree (37ef004): batch17_d 74/74; batch15 with the
only failure B15-A3 (pre-existing, baseline-identical) and
A2/E2/G2 all passing on their own legs (FIX-20 + FIX-21
confirmed first-hand); test_rules_docs 12/12 under the
repo's `python3 -B` convention. One coordinator-side false
alarm, recorded so it is not rediscovered: run WITHOUT -B,
test_lesson_append_transaction_and_proof fails — the test
imports the fixture's append_lesson.py in-process, the
import writes scripts/__pycache__ into the fixture repo,
and the append guard refuses the untracked directory. The
guard is right; the invocation was wrong; -B passes.
Hark intake checkpoint: satisfied — Hark's final red-team
report arrived 2026-11-28, was verified locally and folded
into this batch's scope. Merge + freeze follow this note.

---

## Post-freeze repair (2026-11-29) — proof_allowlist schema registration

Found by Episode 11's text lock — the first governed text lock
sealed under v2.11. The A4 proof reads the episode allowlist from
the evidence role `proof_allowlist` (`_proof_errors`), and
DECISIONS item D1 models the quotes plan on "the proof_allowlist
pattern" — but the v2.11 Class C registration of
EVIDENCE_ROLE_SCHEMAS never registered the role. Under F-18,
every governed text lock that bound its required allowlist
recorded INCOMPLETE, and every one that omitted it failed the A4
proof (41 unknown-word violations on E11's honest text:
possessives, names, terms). The seal path was unsatisfiable; no
standing test had ever run the full seal path with the allowlist
bound (A4ProofWiring exercised `_proof_errors` in isolation).

Repair (minimal, removes no freedom, weakens no check):
`proof_allowlist` registered as schema `word-list` in
EVIDENCE_ROLE_SCHEMAS, with a content validator (JSON list of
non-empty strings, or one whitespace-free token per line) — a
prose file bound under the role now FAILS its content check
instead of merely recording INCOMPLETE. Standing tests added in
scripts/test_episode_state.py (A4ProofWiring:
test_bound_allowlist_records_clean,
test_prose_allowlist_fails_content_check). Suite result on the
episode branch: 156 tests, the same 5 pre-existing failures as
the pristine tree (154 tests; AuditFixes triage receipt,
ColdReviewGate ×2, StillsReviewGate, D6Machine preflight —
unrelated areas, present before the repair).

Disposition under the freeze: this is not a hardening round and
not a viewer-visible escape; it is the frozen gate failing
closed on its first real use, the F-VOICE-1 family ("the
documented CLI path could not seal a stage at all") that
Batches 16/17 themselves repaired for voice. Recorded here and
reported to the owner at the E11 text-lock milestone. Known
residual of the same class: the pre-v2.11 E10 entry also binds
`duration_plan` and `narration_map`, likewise unregistered —
they bind no E11 stage (the evidence-schema check runs at
text_lock only) and are registered only if a real stage needs
them.
