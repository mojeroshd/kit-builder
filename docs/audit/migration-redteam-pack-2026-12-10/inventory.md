> Historical record: migration red-team evidence pack, 2026-12-10; active rules are in docs/RULES.md.

# Step 0 — Inventory (settled counts, direct counting/reading)

- Repo: mojeroshd/kit-builder
- Register built at: 08ec3d09f6fa0c9dcd51315dd32f2de39ff40291
- **Counted at current main: 9461d356d5719d4236b898fed649d107adb05ab9** (verified by
  `git ls-remote` 2026-12-08). Main moved one step past the register's head (the parity
  calibration records commit). Every file counted below was fetched at 9461d35 and its
  size/line count matches what the register recorded at 08ec3d0 (validate_shotlist.py
  6,119 lines; episode_state.py 9,361 lines; youtube_upload.py 104,059 bytes), so the
  move does not affect any count.
- Method: direct counting and reading of the code/docs at 9461d35 (raw fetches at the
  pinned commit; a full clone was started twice and abandoned — VM restart killed the
  first, and the second was superseded by the faster pinned-commit fetches). Nothing
  was modified, committed, or pushed.
- Counting rule (the register's own, §10): each named check counted once, at its home
  table; an enforcement point that re-judges the same check is not double-counted.

## (a) Total distinct production checks — SETTLED: 93 (register said 91)

The register's 91 = 72 blocking + 9 advisory + 1 shadow + 1 measurement + 8 unknown.
Two currently-binding machine checks are missing from it (evidence below): **V1** and
**F9**. 91 + 2 = **93**.

### Blocking — 74 (register's 72 + V1 + F9)

**Still-preflight layers, blocking (15 of the 18 layers in register §2.2)**
(home: `TOOLCHAIN/FROZEN_FORMAT_V1/tools/still_preflight.py`):
1. Input-type check
2. ASR binding
3. Face stage
4. Validator (the layer; its internal checks are counted separately below, per the
   register's convention)
5. Layout manifest (1080p + 540p)
6. Geometry check
7. Word-sync (`word_sync_audit.py` + `acoustic_onsets.py` — one layer, counted once)
8. Narration assembly
9. Window gates
10. Chart-plate-margin
11. Spec-parity (blocking for episodes ≥15; findings-only earlier — era-keyed class)
12. Stills pack
13. Band-fit
14. EndCard
15. Audio denylist

**Validator internal checks (33)** (home: `TOOLCHAIN/FROZEN_FORMAT_V1/tools/validate_shotlist.py`;
direct row count of register §2.3's main table — see (c)):
16. Input/spec/contracts load
17. Episode identity
18. Licence allowlist
19. Claim-value binding
20. Claim coverage
21. Banned-claims scan
22. Duplicate claim ids
23. Narration binding of cues
24. Text fidelity
25. Narration coverage + timeline tiling
26. Duplicate/unknown references
27. Template contracts
28. Contract aspect envelope
29. BarChart ban + superseded templates
30. Mechanism bindings
31. Value ↔ valueText binding
32. Display precision
33. Mandatory-by-condition
34. S6 plate-over-numeric gate
35. Dual resolution
36. Rendered-string audit
37. Asset existence/identity/no-reuse
38. Asset-binding audit
39. Real-backing rule
40. Credit checks
41. Document-content policy
42. DocPage band derivation
43. MapShot path points
44. Camera limits
45. Per-template caps + totals invariants
46. EndCard position
47. First-reveal offset
48. Complexity budgets + static-first

**check_render sections (11)** (home: `TOOLCHAIN/FROZEN_FORMAT_V1/tools/check_render.py`):
49. §A manifest
50. §B pixel probe
51. §C black-screen gate
52. §D highlight proof
53. §E photo motion floor
54. §F credit legibility
55. §G DocPage content floor
56. §H centre-content backstop
57. §I MapShot route registration
58. §J single-line text completeness
59. §K mech proofs

**final_gates gates (8)** (home: `TOOLCHAIN/FROZEN_FORMAT_V1/tools/final_gates.py`;
`CHECK_IDS` at line 45 lists the 7 default gates; sync_offset is the non-default 8th):
60. frame_count
61. av_parity
62. silence
63. black
64. loudness
65. media
66. flash
67. sync_offset (only with `--audio-master`)

**Stage-only machine rules (7)** (home: `docs/STAGE_RULES.md`, enforced by
`TOOLCHAIN/SYSTEM/scripts/python/episode_state.py`):
68. D12 samples measurement
69. D15 asset-mix cap
70. D16 fresh-eyes factual pass
71. F7 final-film cold review record
72. F8 stills-pack review record
73. **V1 voice synthesis take count** — NOT in the register's 91. Evidence:
    STAGE_RULES.md V1 carries the `[machine]` tag; episode_state.py has
    `MACHINE_RULES = {'voice': ('V1',)}` (line 599), `MACHINE_RULE_EFFECTIVE_DATES`
    (line 284) / `MACHINE_RULE_EFFECTIVE_FROM_EPISODE` (line 291), and reads
    `checks.synthesis_requests` at line 6806; `front_audio.py` enforces the same cap
    through `synthesis_ceiling(root)` (line 113, applied at lines 147/176/185).
74. **F9 join determinism spot-check** — NOT in the register's 91. Evidence:
    `render_chunks.py` lines 676–701 (`DETERMINISM_BLOCKING_FROM = "2026-12-06"`,
    `DETERMINISM_BLOCKING_FROM_EPISODE = 15`, `_determinism_governed`), spot-check run
    at the join (line 4493, executing `determinism_check.py`); STAGE_RULES.md F9
    carries the `[machine]` tag. It is not one of final_gates' 8 (different home file).

### Advisory — 9 (all set by `TOOLCHAIN/FROZEN_FORMAT_V1/tools/lean_contract.py`)
75. Face-overlap layer (`face_overlap.py`)
76. Zoom-framing layer (`zoom_framing_check.py`)
77–83. The validator's 7 focal/face-family checks — advisory **only where their
    findings carry the audit stamp**; the per-check split is settled in (d) below:
    focal range shape; MapShot focal-is-dead-data; face-box shape; face-in-frame;
    focal–face proximity; scoped face-box mandate; contract focal-required rule.

### Shadow (in effect) — 1
84. Film parity check (`film_parity_check.py`) — no baked-in floor, no production
    consumer; measures only.

### Measurement-only — 1
85. Asset mix (`asset_mix.py`) — its cap is D15, counted at #69.

### Unknown / no production consumer — 8 (register §2.7, with one correction)
86. design_precheck.py
87. catalogue_check.py — **correction to register §2.7:** it DOES have a production
    consumer. Verified directly in `youtube_upload.py` at 9461d35:
    `_catalogue_check_module()` (line 1721) loads the frozen catalogue_check module,
    `CATALOGUE_MANDATORY_FROM_EPISODE = 15` (line 1826), and the catalogue step runs
    it on the set-visibility route (lines 1890, 1935). Its *audit* half (published
    list vs uploads) still has no recorded firing; the state-machine half is consumed
    by the seal, endcard_check and youtube_upload (register §6). It stays in this
    class only in the register's sense (no check verdict is consumed); the "no
    consumer" wording is wrong and must not be carried into Step 1.
88. docpage_readability.py
89. small_speaker_check.py
90. unexpected_text_scan.py
91. golden_diff.py
92. music_bed.py (verification half; first production use is E16)
93. quota_guard.py

### Candidates examined and NOT added (with the reason each is not a 94th check)
- **D6 (text hold)** — a `[machine]` rule, but its computation is the window-gates
  text_hold sub-gate over the same sealed shotlist (STAGE_RULES.md D6 says so
  explicitly); the seal reading the preflight's result is an enforcement point, which
  the counting rule excludes. Already counted inside #9.
- **D13 / D14** — `[machine]` rules, but at 9461d35 they bind only historical window
  entries (scene_sample entries dated [2026-11-22, 2026-12-06) and
  [2026-11-24, 2026-12-06)); for current entries they are REMOVED. If a future
  inventory chooses to count era-window-only rules as distinct checks, the total
  becomes **95**, not 93. Recorded here so the boundary is explicit, not hidden.
- **gemini_qc.py** — a tool, not a distinct gate. Its stage rule P5 is `[attestation]`
  (counted in the 44 attestation rules, (b) below). In episode_state.py the string
  "gemini" appears only as the cold-review **route name** (`COLD_REVIEW_ROUTE =
  'gemini-web'`, line 541; `STILLS_REVIEW_ROUTE`, line 585) inside the F7/D13 review
  records — no machine consumption of a gemini_qc verdict exists. Design 6's +1 for
  gemini_qc is therefore not sustained; the tool's real E15 catch is recorded in the
  yield ledger under final-film viewing.
- **Acoustic onsets** — part of the word-sync layer (#7), not a separate layer.

## (b) STAGE_RULES.md rule tags — SETTLED: 44 [attestation] / 10 [machine]

Direct count of rule lines in `docs/STAGE_RULES.md` at 9461d35 (regex over
`^- <ID> — …[tag]`; 54 rule lines total):

- **[attestation] 44:** T1, T2, T3, T4, T5, M1, M2, M3, X1, X2, X3, X4, X5, X6, X7,
  V2, V3, V4, V5, V6, V7, D1, D2, D3, D4, D5, D7, D8, D9, D10, D11, F1, F2, F3, F4,
  F5, F6, P1, P2, P3, P4, P5, P6, P7.
- **[machine] 10:** V1, D6, D12, D13, D14, D15, D16, F7, F8, F9.

The register's 37/8 is exactly 44 − 7 (it omitted **P1–P7** from the attestation sum)
and 10 − 2 (it omitted **D13/D14** from the machine sum). The seventh design's
44/10 recount is confirmed.

## (c) Validator internal check count — SETTLED: 33 (+ 7 focal/face = 40 named)

Direct row count of register §2.3's main table = **33 rows** (enumerated at #16–48
above). The "32" figure in one design is not sustained — no 32-row enumeration was
ever produced, and the table itself counts to 33. With the focal/face family, the
validator names 40 checks in total.

## (d) Focal/face family split — SETTLED per finding site (not per check name)

Mechanism (read in full): `lean_contract.py` `advisory_marking()` — a validator FAIL
is excused only when **every** finding in the record's marking carries the stamp
`focal/face audit` / `focal-face audit` (`FOCAL_AUDIT_STAMPS`). One unstamped finding
in the same record leaves the whole validator FAIL blocking. Stamp status below is
from the actual violation messages in `validate_shotlist.py` at 9461d35:

| # | Family check | Stamp? | Status | Code evidence |
|---|---|---|---|---|
| 1 | Focal range shape (malformed `props.focal`) | **No stamp** ("…must be {x, y} with both in [0, 1]") | **BLOCKING** | `check_focal_face`, first branch |
| 2 | MapShot focal-is-dead-data | **No stamp** ("…(gate fix round 8)") | **BLOCKING** | `check_focal_face`, MapShot branch |
| 3 | Face-box shape | **SPLIT BY SITE** | see below | two code sites |
| 3a | — malformed pool face box, inside `check_focal_face` | Stamped "(focal/face audit)" | advisory-eligible | `check_focal_face`, `_valid_face_box` branch |
| 3b | — invalid face box, at the mandate site | **No stamp** ("(face-box mandate, post-E8 fix build)") | **BLOCKING** | scoped-mandate function, ~line 530 |
| 4 | Face-in-frame (face leaves frame under cover crop + camera) | Stamped "(focal/face audit, root-fix build…)" | advisory-eligible | `check_focal_face`, camera-path loop |
| 4a | — same function: no `--assets-dir` given | Stamped "(focal/face audit, root-fix build)" | advisory-eligible | `check_focal_face` |
| 4b | — same function: asset image unreadable | **No stamp** ("cannot read the asset image…") | **BLOCKING** | `check_focal_face`, PIL open except-branch |
| 5 | Focal–face proximity | Stamped "(focal-face audit, post-E8 fix build…)" | advisory-eligible | `check_focal_face`, proximity block |
| 6 | Scoped face-box mandate (no face box and no face_none; unverified face_none) | **No stamp** ("(face-box mandate, post-E8 fix build)") | **BLOCKING** | scoped-mandate function, ~lines 530–565 |
| 7 | Contract focal-required rule (contract requires `props.focal`, none recorded) | **No stamp** ("(stability build; the E7_29 headless-portrait class)") | **BLOCKING** | template-contract check, ~line 622 |

Net: of the 7 named family checks, **2 are stamped throughout** (face-in-frame's
geometric finding, focal–face proximity), **1 is split** (face-box shape), and **4 are
unstamped and stay blocking** (focal range shape, MapShot dead focal, scoped
face-box mandate, contract focal-required) — plus the unreadable-image finding
inside the face-in-frame function is unstamped. This confirms design 7's structural
list and refines design 9's "2 core / 5 advisory" (wrong) and the register §10's
blanket "7 advisory" (wrong). Note the lean_contract docstring's own summary
("a malformed focal, a dead map focal, an unreadable image carry no stamp") matches
this reading; it does not mention that the malformed-face-box finding inside
`check_focal_face` **does** carry the stamp (3a) — a wording gap in the docstring,
recorded here.

## (e) Seal machinery rows — SETTLED: 19 (register §10's "15" is the register's own error)

Direct row count of register §7's table = **19 rows**: episode-state self-hash seal;
receipt/chain binding; artifact hash-binding; hash-bound sub-bindings; tool-hash
(staleness) binding; seal gate functions; HMAC signing of run records;
verify-and-sign bridge; preflight record self-hash; render-path self-hashes;
dispatch/rollup self-hashes; package record; adjudication machinery; gate-outcome
hash bindings; verdict vocabulary boundary; narration alignment seal; exceptions
register; packet overrides; completion markers.

Code verification (cheap, done): every home file named in §7 exists in the tree at
9461d35 (seal_key.py, verify_and_sign_run_record.py, adjudication.py,
adjudicate_run_record.py, render_gate_ruling.py, council_roster.json,
completion_marker.py, narration_alignment.py, check_runner.py,
package_render_inputs.py, dispatch_runner.py, run_rollup.py — all under
`TOOLCHAIN/FROZEN_FORMAT_V1/tools/` except verify_and_sign_run_record.py under
`TOOLCHAIN/SYSTEM/scripts/python/`). The self-hash seal piece was additionally
**executed**: `_seal` (episode_state.py lines 701–712: canonical JSON minus
`state_sha256`, sort_keys, indent 2, trailing newline, SHA-256) recomputed over 10
real records (the 9 closed packets + E13) — **all 10 seals recompute TRUE**
(see closed-packets-status.md).

## (f) exceptions-register.json — SETTLED: exactly 4 rows (W1–W4)

Read in full at 9461d35 (`docs/exceptions-register.json`, `exceptions` array):

| Row | Rule | Packet / stage | Expires |
|---|---|---|---|
| W1 | X2 | e1-1929, text_lock only | 2027-02-20 |
| W2 | X2 | e1-1929, text_lock only | 2027-02-20 |
| W3 | X2 | e6-wildcat, text_lock only | 2027-02-20 |
| W4 | D15 | e11-morgan-belmont, scene_sample only | 2027-02-27 |

All four sit on already-closed episodes. Register §1's "waivers W1–W7+" is wrong at
this head; register §7's own row ("rows W1–W4 at this head") is right.

## (g) final_gates.py threshold constants — SETTLED: 4 top-level + 8 SYNC_*

Direct read of `final_gates.py` at 9461d35. The register's "three code-pinned
constants" is wrong, and the designs' "4 + 7 SYNC_*" is wrong on the SYNC count:

- Top-level threshold constants (lines 57–60): `AV_PARITY_MAX_ABS_S = 0.05`,
  `LOUDNESS_MIN_LUFS = -15.5`, `LOUDNESS_MAX_LUFS = -14.5`,
  `TRUE_PEAK_MAX_DBTP = -1.0` — **4**.
- SYNC_* constants (lines 315–322): `SYNC_WIN_S`, `SYNC_PEAK_FLOOR`,
  `SYNC_ENV_FLOOR`, `SYNC_GRAIN`, `SYNC_RATIO_BAND`, `SYNC_FAIL_FRAC`,
  `SYNC_CONSEC`, `SYNC_ACTIVE_RMS` — **8** (all serving the non-default sync_offset
  gate).
- Everything else comes from `src/deliverable-spec.json`, as the register says.

## Also counted (context, not a dispute item)
- Test-suite files at 9461d35 by the register §5 pattern (`*_tests.py`, `*_test.py`,
  `test_*.py` over the recursive tree): **242** (register said 239 at 08ec3d0; the
  difference is consistent with test files added by the commits between the two
  heads — recorded, not investigated further).
- Era keys: not recounted (register §6: 20+ in the seal core + 8 outside; no design
  disputed the inventory, only its fate).

## NOT settled (plainly)
1. **Which row the "32" validator claim dropped** — unknowable from the answers; moot,
   because the table itself was counted directly (33).
2. **D13/D14 counting convention** — the 93 total excludes them because they bind no
   current entry; a convention that counts era-window-only rules gives 95. This is a
   definition choice for Step 1 to adopt explicitly, not a counting error either way.
3. **Suite-file delta 239 → 242** — recorded, not traced file-by-file (outside the
   Step 0 dispute list).
