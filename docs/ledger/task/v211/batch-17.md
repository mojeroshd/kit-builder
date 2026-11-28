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
- [ ] Seal runs the run record through the (B17-8-strengthened)
      roll-up validator.
- [ ] fg.spec_sha256 compared by VALUE to the episode ResolvedSpec;
      the "or bound earlier in the chain" branch is deleted.
- [ ] Completeness: record must contain EXACTLY the closed mandatory
      gate set for its delivery profile, all PASS (INV-1).
- [ ] Every gate entry names the SAME deliverable hash; the hash is
      taken from the open descriptor the sealer itself reads
      (DuckA-F12 TOCTOU closed).
- [ ] HMAC keying: recorder signs each run record at record time;
      seal verifies BEFORE content checks. Key read from the protected
      files location (~/workspace/user/files/Seal-HMAC-Key.txt, 0600);
      absent key = refusal, no unkeyed fallback. Key value never
      logged, printed, committed, or placed in any fixture/pack.
- [ ] Fixtures: S-3/DuckA-F3/F4/F5 shapes; omitted-gate; cross-file
      substitution; empty-string variant; unsigned record; wrong-key
      record; ±1-field variants of each.
- Exit: all fixture shapes refuse; an honest record minted by the real
  recorder seals.

### B17-2 Registers + overrides
- [ ] One `_applicable_rows()` loader is the ONLY way to obtain a
      register row; all consumers (waiver / NA / backfill) use it.
- [ ] Loader enforces per row: rule match, canonicalized record-path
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

## Segment B — media measurement

### B17-5 Flash model (Q2: drop tiles, 2–1)
- [ ] Tile qualification DELETED as a gate input: whole-frame changing
      area (union of both directions) vs the ≥25% combined-area
      threshold; spatial distribution kept as diagnostics only.
- [ ] Trail pairing: baseline resets after a completed pair; reversal /
      staircase / asymmetric-sawtooth semantics stated in code + docs.
- [ ] ONE formula-defined chromatic leg (red contribution over total);
      no colour named in code; all channels linearized before luma.
- [ ] Single decode + 2×2 min/max pooling (both parities, both axes).
- [ ] Input precondition declared: CFR + full-resolution source; VFR
      or sub-sampled input refuses as "not measurable here".
- [ ] F-5 code fix: the 2*med_period burst-erasure merge fixed on the
      CFR path; 29.97 / 25 fps fixtures added.
- [ ] Pinned exhibits MUST NOT MOVE: inv 21 flashes, redphase 39,
      patch PASS. E9/E10 re-judged old-vs-new side by side (report
      only; shipped episodes untouched).
- [ ] Fixtures: all round stimuli (F-1 waves, F-2 distributed strobe,
      counter-phase, 1 px stripes both orientations, red variants) +
      uniform 26–33% strobe + staircase/sawtooth shapes.
- Exit: compliant waves PASS; every strobe shape FAILs; pinned
  exhibits unchanged.

### B17-6 Face + ink
- [ ] 6a: eye_path per DETECTION on its own landmarks/box; NO
      absorption — every detection measured; an unmeasurable detection
      fails closed individually.
- [ ] 6a: Section A judges every band of every plate (zero /
      duplicate / overlap / ordering cases).
- [ ] 6b: oracle ink = per-pixel deviation from a local background
      estimate in LINEAR light incl. a chromatic term; no shared
      constant or luma-only signal with measure_text_block;
      order-asserting meta-test ships.
- [ ] G-3 disposition: max_magnification derived from plate geometry,
      or recorded here as pinned design with its reason.
- [ ] Fixtures: Opus-3 stacked-detection shape; faint-ink 224-on-246;
      iso-luminant chromatic text shape.
- Exit: Opus-3 shape FAILs; honest plates PASS.

### B17-9 Sync (Q3: aggregation change)
- [ ] Windows 2.5 s; sub-frame (200–250 ms) envelope correlation over
      master-active frames.
- [ ] Energy-RATIO floor (film vs master) on master-active windows —
      a constant music bed cannot mask muted narration.
- [ ] Cross-window gain consistency; aggregate verdict: ≤0.5% of film
      failing + consecutive-failing-duration cap.
- [ ] Duration bound: tails measured or FAIL; per-window lag bound on
      EVERY window incl. the tail.
- [ ] ONE tolerance (one frame at episode fps) shared by bake + sync.
- [ ] Fixtures: T-1 at 74% and ~45–48% (muting AND non-silent
      substitution); music-bed masking; T-4 both directions; mid-film
      jump + compensating jump.
- Exit: substitution and muting FAIL; honest masters PASS incl. pauses.

## Segment C — production paths

### B17-7 Assembly
- [ ] --join-only DELETED as a public producer path; join is internal
      to the one guarded assembly command.
- [ ] Gate-trio precondition at the single artifact-EMISSION choke
      point; missing inputs REFUSE (no derivation authority).
- [ ] Chunk contract: FULL ordered stream-parameter equality (dims,
      fps/timebase, pixel format, SAR, colour, x264 level + SPS/PPS
      parity, audio codec/rate/layout) across chunks and vs spec.
- [ ] Governed records missing binding fields refuse (INV-1).
- [ ] enumerate_inputs: no inode pruning; symlink targets resolved by
      realpath, hashed by content; renderer env = constructed
      allowlist env (Q4), fingerprinted by hash of the constructed dict.
- [ ] Production gate runs take NO ad-hoc --spec/--limits; ResolvedSpec
      comes from the episode manifest (INV-2).
- [ ] Fixtures: A-1..A-5 shapes + DuckA-F9/F10 shapes.
- Exit: every ungated/mixed shape refuses; honest assembly seals.

### B17-8 Roll-up + runner
- [ ] Populations keyed by (task, build); contradiction detection
      keyed on EVIDENCE (episode key; artifact hashes under two ids).
- [ ] Closed task manifest per run: an undeclared task id refuses.
- [ ] Escape walk clears _last_pass on FAIL; ADJUDICATED /
      NOT_APPLICABLE predecessors named with evidence; R-3 dead metric
      made reachable or removed (disposition recorded here).
- [ ] --attempt flag DELETED; attempts assigned by atomic O_EXCL
      claim; quota try/finally + stale-reservation reconciliation at
      next start; sibling discovery by rglob.
- [ ] task_id charset at creation: ^[a-z0-9][a-z0-9._-]{0,63}$ (TR39
      table and homoglyph list deleted).
- [ ] validate() uniform strictness: bools rejected in every numeric
      field; non-finite rejected everywhere; negative durations/counts
      rejected.
- [ ] Fixtures: R-1 (3 variants), R-2 escape walk, Sol-5/Gemini rename,
      R-4 runner shapes, R-5 confusable/type shapes.
- Exit: all shapes refuse or attribute correctly.

### B17-3 Publish path
- [ ] verify_state_record uses the shared deliverable-hash resolver
      (INV-2) — render-record document, never the MP4 (U-1).
- [ ] Alignment bound by hash to the sealed voice entry; narration to
      text_lock; validate_srt receives duration_ms (U-2).
- [ ] set-visibility: upload-record + video_id + video_sha256 checks
      UNCONDITIONAL; caption binding read from the sealed final_package
      (no caller flag); track ID + language verified against the upload
      record locally. NO raw byte-hash serving compare; canonicalized
      cue assertion runs as a post-publish check (reported, unsealed).
- [ ] Short cues derived from the alignment where provided; floor
      extension clamps at next_start − min_gap (U-4 + rapid-cue
      collision).
- [ ] Fixtures: E10's real sealed state (honest PASS); forged U-2
      alignment; back-to-back short cues.
- Exit: honest E10 state verifies; forgeries refuse.

### B17-4 Spec schema
- [ ] Safety/compliance constants LEAVE the spec (photosensitivity,
      av_parity, loudness ceiling, render_checks disables) → code-owned
      constants.
- [ ] Schema fails closed: any remaining numeric key without a range
      or derived_from is a load error (meta-test walks the schema).
- [ ] min_separation derived from episode fps in exact frame rationals.
- [ ] Cross-field feasibility invariants: combined values cannot make
      a gate mathematically unable to fail.
- [ ] One authoritative loader hands every consumer the validated
      object (INV-2).
- [ ] Fixtures: schema-generated boundary tests + one fixture per
      executed exploit (P-1, Opus-7, Sol-7, DuckB-1/2/3).
- Exit: every poison spec refuses at load.

## Segment D — suite, docs, acceptance

### B17-10 Suite + docs
- [ ] Attack corpus (44 CONFIRMED + PARTIAL constructions) becomes
      standing fixtures, minted per INV-3. Lands LAST.
- [ ] Exemptions exist only as typed fields on verdicts via the one
      verdict API; keyword-grep scanner replaced by an import-boundary
      check + behavioural fixtures.
- [ ] seal:quotes dead adapter + CONTROL-PLAN row DELETED (after the
      build verifies no live E9/E10-era consumer).
- [ ] Doc-test registry gains CONTROL-PLAN.md, DECISIONS.md,
      STYLE-AND-NICHE-CHANGE.md (pre-existing failure on ed25a32).
- [ ] B17-8 artifact-deletion BLOCKED asserted as BLOCKED.
- [ ] All 12 PARTIALs carry a written disposition in this ledger.

### Acceptance (coordinator)
- [ ] Baseline diff explained line by line (only pre-declared verdict
      changes).
- [ ] Full suite green on the final tree; fresh-copy end-to-end run in
      another path.
- [ ] Corpus replay (E1, E3–E10, LAB): zero unexplained diffs.
- [ ] E9/E10 flash re-judgement reported side by side.
- [ ] Lessons appended; DECISIONS entry for Q1 keying (closes
      R-B16-S1) + Q2/Q3/Q4 outcomes.
- [ ] Merge to main; library FREEZES — gated on the Hark intake
      checkpoint (Hark report arrived + folded in, or the owner states
      he is not sending it). Then E11 opens.
