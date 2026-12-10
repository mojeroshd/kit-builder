> Historical record: migration red-team evidence pack, 2026-12-10; active rules are in docs/RULES.md.

# Staged migration design: documentary toolchain onto the lean release contract

Repo `mojeroshd/kit-builder` at `08ec3d09f6fa0c9dcd51315dd32f2de39ff40291`. Read-only design. Sources: register.md, the DECISIONS extract, PACK-CONTENTS.md, and repo files at the pinned commit (`lean_contract.py`, `closed-packets.json`, `exceptions-register.json`, `RULES.md`).

## A. End-state table (91 production checks)

Codes: C1..C6 = the contract category, c = core test, s = subordinate test inside it. Row ids are mine (P=preflight layer, V=validator internal in register 2.3 order, F=focal/face family and face layers, R=check_render section, G=final_gates gate, T=stage machine rule, U=consumer-less tool). The register's table has 33 validator rows, which matches its count of 33.

| Id | Check | End state | Role / merged into | Evidence (register unless noted) |
|---|---|---|---|---|
| P1 | Input-type check | Build precondition (abort, not a verdict) | runner load step (not a verdict) | No firing recorded; a binary-as-text input cannot be consumed by the next layer anyway |
| P2 | ASR binding | C4 (subordinate) | word-sync input binding (stays a test) | Hash comparison; E15 DECISIONS entry names it with word-sync as passed blocking class |
| P3 | Face stage | Advisory | face_framing family (producer of face records) | Feeds only the advisory face layers; NO_LEGAL_PLACEMENT sits on the same ground as face_overlap (E15 fired, now advisory) |
| P4 | Validator (layer shell) | Merged away | dissolved: its checks are classified one by one (rows V1-V33, F1-F7) | Register 2.3: no tier inside the tool; the layer-level class only existed because of the stamp trick |
| P5 | Layout manifest 1080p+540p | C3 (subordinate) | feeds geometry; build failure = abort | Needed by every later layer; no separate firing |
| P6 | Geometry check | C3 design-time framing (core) | core test of design-time framing | Owner-caught E14 chart label defect is the geometry class (chart_plate_margin retro FAIL, DECISIONS 3037) |
| P7 | Word-sync (+acoustic onsets) | C4 word-sync (core) | core test of word-sync | E9: 94 firings, 0 true (stamp form). E14: acoustic form found 41 real violations over 939 reveals while stamp form read PASS. E15 INCOMPLETE = machinery gap |
| P8 | Narration assembly | Merged away | into V10 narration coverage + tiling (one test, C4s) | Register 8: same sealed shotlist/narration ground; no firing for either |
| P9 | Window gates | Retired | text_hold leg merges into validator D6 hold (advisory) | Register 8: PASS, empty violations in all 5 sealed records E11-E15; zero catches |
| P10 | Chart-plate-margin | Merged away | into P6 geometry as one more rule | Retro real catch E14 (6 violations on E14_35); E15 measured 0 enforced labels |
| P11 | Spec-parity | C3 (subordinate) | subordinate of design-time framing | Retro real catch E14 (six NumberCard kickers never reached screen, DECISIONS 3113); E15 PASS 446 fields. Era split removed (PARITY_FROM_EPISODE=15) |
| P12 | Stills pack | Retired | consumers F8 and F9 both retired | No firing; only consumer is cold-review kit that sample-stage removal already dropped |
| P13 | Band-fit | Retired | merged pair with check_render D (also retired) | PASS in every sealed record E11-E15; band is derived not authored (V27) |
| P14 | EndCard | Advisory | simplified: promise names catalogue queue head | Retro-only (E14 pre-fix 'PANIC OF 1907'); never fired in production |
| P15 | Audio denylist | Retired | owner viewing (C6) is the backstop | Zero firing; single PASS record (E15); origin E6 |
| V1 | Input/spec/contracts load | Build precondition (abort, not a verdict) | builder input handling | structural |
| V2 | Episode identity | Build precondition (abort, not a verdict) | id consistency only; era-scoping role deleted | era scope |
| V3 | Licence allowlist | C2 licence record (core) | core test of licence record; missing licence always fails (era >=14 removed) | Zero production firing; E14 prefix matcher wrongly refused 6 real strings (DECISIONS 2977) = false-fail evidence -> simplify, do not retire (a contract category) |
| V4 | Claim-value binding | C1 claim binding (core) | core test of claim binding | Fired E15 as INCOMPLETE (ledger lacked claim_value, DECISIONS 3245): a shape gap, not a wrong figure |
| V5 | Claim coverage | C1 (subordinate) | uncovered figure = INCOMPLETE; era >=15 removed | Same E15 packet; no standalone firing |
| V6 | Banned-claims scan | Advisory | report only; per-source/structured excuse split deleted | E15: 4 firings, all refuted claims the excuse rule could not reach (false class) |
| V7 | Duplicate claim ids | C1 (subordinate) | ledger integrity | No firing |
| V8 | Narration binding of cues | C4 (subordinate) | cues reproduce the sealed narration | No firing |
| V9 | Text fidelity (dropped negation) | C1 (subordinate) | on-screen words true to narration | No firing recorded |
| V10 | Narration coverage + tiling | C4 (subordinate) | absorbs P8 | No firing |
| V11 | Duplicate/unknown references | Build precondition (abort, not a verdict) | builder input handling | structural |
| V12 | Template contracts | Build precondition (abort, not a verdict) | builder input handling | structural |
| V13 | Contract aspect envelope | Advisory | report | No firing |
| V14 | BarChart ban + superseded templates | Retired | pure era rule (>=13/>=14); unknown template then hits V12 | Era-only content |
| V15 | Mechanism bindings | Advisory | reveal-vs-anchor-onset leg merges into word-sync (P7) | No firing; timing leg duplicates P7 |
| V16 | Value<->valueText binding | C1 (subordinate) | printed text = formatted number | No firing |
| V17 | Display precision | C1 (subordinate) | displayed precision = claim precision | No firing |
| V18 | Mandatory-by-condition | Advisory | report | No firing |
| V19 | S6 plate-over-numeric | Advisory | report | No firing |
| V20 | Dual resolution | Merged away | into P5/P6 (both resolutions already built) | Duplicate of manifest build at 540p |
| V21 | Rendered-string audit | Advisory | report; keeps E1 'locked text' leak class visible | Last real hit E1 |
| V22 | Asset existence/identity/no-reuse | C2 (subordinate) | identity verdict PASS = licence record belongs to this file; existence -> PRE; no-reuse -> ADV | E15 duplicate photograph under two credits escaped no-reuse; caught by C6 viewing |
| V23 | Asset-binding audit | C2 (subordinate) | shot's asset = audited asset | No firing |
| V24 | Real-backing rule | Advisory | report | No firing |
| V25 | Credit checks | C2 (subordinate) | only 'credit equals pool record' blocks (attribution is part of the licence); shape/institution legs ADV | No firing |
| V26 | Document-content policy | Advisory | report | No firing |
| V27 | DocPage band derivation | Advisory | report; makes band-fit unnecessary | No firing |
| V28 | MapShot path points | Advisory | report | No firing |
| V29 | Camera limits | Advisory | report | No firing |
| V30 | Per-template caps + totals invariants | Advisory | report (incl. D6 hold, merged with P9 text_hold) | No firing |
| V31 | EndCard position | Advisory | report | No firing |
| V32 | First-reveal offset | Advisory | report | No firing |
| V33 | Complexity budgets + static-first | Advisory | report | No firing |
| F1 | Validator focal/face: focal range shape | Advisory | face_framing family, one report, tagged by check id | E13: 25-violation validator FAIL incl. face/focal; E15: 5 findings. Three duplicate judgements over the same face records (register 8) |
| F2 | Validator focal/face: MapShot focal dead data | Advisory | face_framing family, one report, tagged by check id | E13: 25-violation validator FAIL incl. face/focal; E15: 5 findings. Three duplicate judgements over the same face records (register 8) |
| F3 | Validator focal/face: face-box shape | Advisory | face_framing family, one report, tagged by check id | E13: 25-violation validator FAIL incl. face/focal; E15: 5 findings. Three duplicate judgements over the same face records (register 8) |
| F4 | Validator focal/face: face-in-frame (cover-crop geometry) | Advisory | face_framing family, one report, tagged by check id | E13: 25-violation validator FAIL incl. face/focal; E15: 5 findings. Three duplicate judgements over the same face records (register 8) |
| F5 | Validator focal/face: focal-face proximity | Advisory | face_framing family, one report, tagged by check id | E13: 25-violation validator FAIL incl. face/focal; E15: 5 findings. Three duplicate judgements over the same face records (register 8) |
| F6 | Validator focal/face: face-box mandate | Advisory | face_framing family, one report, tagged by check id | E13: 25-violation validator FAIL incl. face/focal; E15: 5 findings. Three duplicate judgements over the same face records (register 8) |
| F7 | Validator focal/face: contract focal-required | Advisory | face_framing family, one report, tagged by check id | E13: 25-violation validator FAIL incl. face/focal; E15: 5 findings. Three duplicate judgements over the same face records (register 8) |
| F8 | Face-overlap layer | Advisory | face_framing family | E15 FAIL (56 violations + 1 incomplete); failed shipped-approved episodes = miscalibrated (clause 5) |
| F9 | Zoom-framing layer | Advisory | face_framing family | E15 32 violations; E14 shipped/approved 30 violations = miscalibrated (clause 5) |
| M1 | Asset-mix measurement | Advisory measurement | advisory report (absorbs D15) | Only E11 breach (66.036% vs 40%) ever; E12-E15 under cap |
| S1 | Film parity check | Shadow | stays shadow, still no floor | Built 2026-12-07; no consumer; needs 3-episode calibration before any floor |
| R-A | check_render A manifest | Merged away | box rules into P6 geometry (one pass over the manifest); DocPage/credit/camera rules ADV | Duplicate of geometry ground; E13 doc-zoom-centre FP |
| R-B | check_render B pixel probe | Advisory | element-presence report (absorbs C,H) | No true firing recorded; first candidate for promotion to C5 only on a ledger escape |
| R-C | check_render C black-screen | Merged away | into R-B; final_gates black covers the file | Duplicate |
| R-D | check_render D highlight proof | Retired | band derived by V27 | Fired E12 x14, E13 x3, every one frame-proven false |
| R-E | check_render E photo-motion floor | Advisory | report | E13 firing unlabelled in the register |
| R-F | check_render F credit legibility | Advisory | report | No firing |
| R-G | check_render G DocPage content floor | Advisory | report | E13 marginal miss |
| R-H | check_render H centre-content | Merged away | into R-B | Duplicate |
| R-I | check_render I MapShot registration | Advisory | report | No firing |
| R-J | check_render J single-line completeness | Advisory | report | No firing |
| R-K | check_render K mech proofs | Advisory | report | No firing |
| G1 | final_gates frame_count | C5 render integrity (core) | core of render integrity | Real catches: E14 and E15 first assemblies (video 200.26 s vs 593.39 s audio) |
| G2 | final_gates av_parity | C5 render integrity (core) | core | Same collapsed-timeline catches |
| G3 | final_gates silence | C5 (subordinate) | subordinate | No firing |
| G4 | final_gates black | C5 (subordinate) | subordinate | No firing |
| G5 | final_gates loudness | C5 (subordinate) | subordinate | No firing |
| G6 | final_gates media (stream/codec/container/grid) | C5 (subordinate) | subordinate; the bitrate floor moves to shadow until recalibrated | E13 bitrate 7,941 < 8,000 failed an approved episode = miscalibrated (clause 5); structural legs never fired |
| G7 | final_gates flash | Advisory | report; owner decision flagged in F1 | Fired E11-E14, every case a transition/cut artefact |
| G8 | final_gates sync_offset (--audio-master) | Retired | not in default gate set; word-sync covers audio to text | Never in default set |
| T1 | D12 samples measured | Retired | sample-stage machinery | Sample-stage review already removed from E15; no firing |
| T2 | D15 asset-mix cap | Merged away | into M1 measurement | One firing E11 (waived W4) |
| T3 | D16 fresh-eyes factual pass | C6 final-film viewing (core) | core of final-film viewing: cold pass record naming the film hash | E15 Gemini QC pass 1 caught one photograph under two credits (E15_02/E15_06): the only confirmed production catch of this kind |
| T4 | F7 final-film cold review | Merged away | into T3 (same record) | E15 Gate 5 refusal came from F7's binding under a QC waiver |
| T5 | F8 stills-pack review | Retired | stills pack retired | No firing |
| U1 | design_precheck.py | Retired | shares one implementation with the validator | Zero production firing; E13 proof is a fixture |
| U2 | catalogue_check.py (uploads comparison) | Retired | state machine collapses to queue/published | One real-data PASS |
| U3 | docpage_readability.py | Retired |  | No firing since before E9 |
| U4 | small_speaker_check.py | Retired |  | No firing since E6 |
| U5 | unexpected_text_scan.py | Retired |  | Last catch E7 |
| U6 | golden_diff.py | Retired | library tool, not an episode check | No firing |
| U7 | music_bed.py verification half | Shadow | new 2026-12-07; first use E16 | Clause 4: new check enters shadow |
| U8 | quota_guard.py | Retired | not a check; no consumer | none |

**Tally (computed from the table, sums to 91):**

- C1 claim binding (core): 1
- C1 (subordinate): 5
- C2 licence record (core): 1
- C2 (subordinate): 3
- C3 design-time framing (core): 1
- C3 (subordinate): 2
- C4 word-sync (core): 1
- C4 (subordinate): 3
- C5 render integrity (core): 2
- C5 (subordinate): 4
- C6 final-film viewing (core): 1
- Advisory: 34
- Shadow: 2
- Retired: 16
- Merged away: 9
- Build precondition (abort, not a verdict): 5
- Advisory measurement: 1
- **Blocking in the end state: 24** (was 72). Advisory + measurement: 35. Shadow: 2. Retired or merged away: 25. Build preconditions: 5.

**Rows outside the register's 91 (the register's §10 composition omits them; I flag the gap):**

| Id | Check | End state | Why |
|---|---|---|---|
| X1 | Join determinism spot-check (F9, `render_chunks.py:683-701`) | Retired | Fired E14 (49/76 probes over) with no wrong content; N/A E11-E13; failed a shipped approved episode (clause 5). Its stills-pack input is retired with P12 |
| X2 | `gemini_qc.py` machine QC (P5) | Tool of C6 (the cold pass), not a separate gate | The only confirmed production catch of the list (E15) |

**Counting discrepancy.** Register §7 says 15 seal pieces but its table lists 19 rows. Section D works from the 19 rows.

**Definition of a real catch (applied to every row above).**
- **T1, production catch:** the check fired on a real episode's own data inside the production flow, before delivery, and the finding was confirmed against the film or packet (frame-verified, owner-confirmed, or the content was fixed because of it).
- **T2, confirmed retrospective:** the check run later on a packet names a defect the owner independently confirmed in the shipped film. Examples: acoustic onsets on E14, chart margin on E14, spec-parity on E14.
- **Not a catch:** a false positive, a machinery-gap INCOMPLETE (E15 claim ledger shape, E15 master locator), a synthetic or fixture reconstruction, or a grammar-round finding on a matcher.
- **Rule:** zero T1 and zero T2 in E11-E15 means retire. Zero T1 with T2 means keep, advisory unless in a category. A check that fired only falsely or by machinery gap means retire or merge. A check inside a category with no catches (licence, silence, black, loudness) is simplified, never retired, because retiring it removes a contract category.
- **Honest limit:** the register has per-check firing data only for the checks in §2.6. For the 33 validator internals there is no per-check ledger, so no validator check is retired on yield. The ones I retire (V14) or demote are decided by contract class or by era-only content. Step 1 adds the per-check ledger.


## B. Category mechanism

**Reading of register §9.1 that I implement: the six are categories, each defined by an enumerated list of tests. Only listed tests block.**
- Not "six literal tests". The contract's own names ("claim binding", "design-time framing") cannot each be one test, and the register's §2.1 already lists several per category.
- Not "categories that silently subsume layers". That is today's drift: no code maps layers to categories, so every layer blocks on its own.
- Clause 2 ("everything else is advisory") defines the class: a check with no entry in the category table is advisory by definition. Clause 4 ("only on evidence") governs deleting a check or changing a check inside a category. This is how the two clauses fit. Proposed as a one-line clarification in RULES C03 (section F).

**Where class assignment lives.** One frozen-tools module, `release_contract.py`, replaces `lean_contract.py` (153 lines). It holds one dict from check id to `C1..C6 | ADV | SHADOW`, plus one function, `blocking_failures(verdicts)`. Both the render driver and the publication check call that function. Nothing else assigns a class. Illustration:

```python
CLASS = {"claim_value_binding": "C1", "licence_allowlist": "C2", "geometry": "C3",
         "word_sync": "C4", "final_gates.frame_count": "C5", "face_overlap": "ADV"}
def blocking_failures(verdicts):  # PASS, or a non-blocking FAIL on ADV/SHADOW, passes
    return [k for k, v in verdicts.items()
            if CLASS.get(k, "ADV").startswith("C") and v != "PASS"]
```

Absence is never a pass: a category test with no verdict is INCOMPLETE and blocks. That is the contract's fail-closed shape, and `check_runner.py`'s PASS/FAIL/INCOMPLETE vocabulary survives for it.

**Preflight flow.** The stop-on-failure flow is deleted. The runner executes every layer, writes one plain `preflight.json` with every verdict and finding, and exits non-zero only if `blocking_failures` is non-empty. A FAIL or INCOMPLETE on an advisory layer is recorded and the run continues. Contract clause 2 says the same: executed and reported, no repair rounds. The preflight record is no longer a precondition artefact the render must find. See D for the inline-run design.

**What each of the 15 blocking preflight layers becomes** (details in A): input-type becomes a runner precondition. ASR binding is C4 subordinate. Face stage is advisory. The validator layer dissolves into its checks. Layout manifest is C3 subordinate. Geometry is C3 core. Word-sync is C4 core. Assembly merges into the validator's coverage/tiling test (C4). Window gates and band-fit are retired. Chart margin merges into geometry. Spec-parity is C3 subordinate. Stills pack is retired. EndCard is advisory. Audio denylist is retired. Five of the 15 stay as blocking tests: ASR binding, layout manifest, geometry (which absorbs chart margin), word-sync and spec-parity. Assembly lives on as the validator's C4 coverage/tiling test. The other eight are advisory, retired, a precondition or dissolved.

**Validator internal advisory tier (§9.2).** The validator keeps "find everything". Every violation gets a stable `check_id` (mechanical tagging; message text unchanged). The validator reads the `CLASS` table. Its summary prints `BLOCKING n / ADVISORY m`, and it exits 1 only for a blocking FAIL or an INCOMPLETE of a blocking test. The "focal/face audit" substring stamp is deleted. A consumer that runs the validator alone now gets the same answer as the preflight, because the tier lives in the tool. The `check_id` list is also the per-check yield ledger that does not exist today.

**Structural preconditions.** Five checks (input-type, load, identity, duplicate/unknown references, template contracts) do not judge the film. They stop the manifest build because it cannot consume the input. They are not a class, and I add no seventh category. **Risk:** I have not verified that `build_manifest.mjs` rejects each of them. Step 1's proof tests this with mutated scratch copies.

**Render integrity (C5), and §9.6.** One tool judges the film: `final_gates.py`, with no release path of any kind. `check_render.py` becomes wholly advisory, so its adjudication path has no purpose: an advisory FAIL never blocks, and there is nothing to release. A real C5 FAIL means the file is broken and is fixed or re-rendered. A false C5 FAIL is a calibration breakage that clause 3 allows fixing mid-episode, and clause 5 shadows the offending leg. So the two tools no longer disagree: only one of them can block.

**Final-film viewing (C6).** One record, `release.json`, carries `cold_pass` (by Gemini QC or the owner) and `owner_view`. Each names the film sha256. There is no waiver concept in this category.



### B.2 The remaining disagreements (register §9.2-§9.6) and the unwired items

- **§9.2 validator advisory tier:** resolved above (check ids plus the `CLASS` table inside the validator).
- **§9.3 V1 coded ceiling:** the seal's V1 machine check (legacy bound of 5) is deleted with the seal. The only enforcement left is `front_audio.py`'s constant `1`, at the point where provider spend happens. So the question "which mechanism refuses a 2-take E11+ entry" has one answer. I have not read `front_audio.py` here; step 7's proof is its existing cap suite plus a 2-take negative.
- **§9.4 era-dependent classes:** every split in the contract's class list is gone for open packets (section C). The contract's text needs no change.
- **§9.5 D13/D14:** the rule text and the code now agree by deletion. D13/D14/F8 and the review-kit machinery are removed from both. For closed packets the question does not arise (hash-only). STAGE_RULES.md is marked "Superseded" (RULES C38 forbids silent deletion).
- **§9.6 check_render vs final_gates:** resolved above (one blocking tool, no release path).
- **The 37 attestation rules:** retired as gate items. The gate checks only presence and shape and never the underlying fact (STAGE_RULES audit note 2026-11-22), so they cannot be a contract category, and clause 2 makes them advisory by definition. An advisory test that cannot fail is not a test. They stay as the agent's checklist text only. P5 becomes the C6 cold-pass tool. X3/X5 are already the validator's claim binding (V4/V9).
- **The 8 consumer-less tools:** seven are retired, with reasons in table A. `design_precheck` shares its implementation with the validator, so only its CLI goes. `music_bed.py`'s verification half is the exception: it is new (2026-12-07) with its first use in E16. Clause 4 says a new check enters shadow, so I wire it in as shadow, report-only. **I do not wire in** any consumer-less tool as blocking, because none has a catch.
- **The licence-record complication:** it has zero catches and is also category C2. The category is fixed by contract, so I do not retire it. I simplify it (V3: allowlist match plus always-fail on missing), and the false refusals in the E14 prefix matcher are the only yield evidence it has. From E16 on its firings are recorded per check id.


## C. Era removal plan

**Replacement for episode/date keying: one split, the closed-packet list.** A packet on `docs/ledger/closed-packets.json` is hash-only. Every other packet gets the current code, with no `episode >= N` branches. All open packets are future episodes, so every era rule becomes always-on, or disappears with its subject.

**Precondition found in the repo (verified at the pinned commit).** `closed-packets.json` lists E1, E3, E4, E5, E6, E7, E8, E11 and E12. **E13, E14 and E15 are not listed**, and nor are E9 and E10. The register treats E13-E15 as shipped. Under the file's own rule, "a record not listed here is open and keeps the full check set". Removing era branches would therefore change how E13-E15 are judged. Step 0 closes them before any gate code changes.

| Era key or family | Fate | Contract clause that permits it |
|---|---|---|
| Seal-core stage-rule eras: LEGACY_CUTOFF, COLD_REVIEW_FROM, GOVERNANCE_CUTOFF, NA_FORBIDDEN_FROM, EVIDENCE_FROM, V1 MACHINE_RULE, STILLS_REVIEW_CUTOFF, ALIGNMENT_FROM, SINGLE_TAKE_FROM, REPAIR_LOG_BINDING_FROM, D12_MEASUREMENT_FROM, FACTUAL_REVIEW_FROM, ROOTFIX_BINDING_FROM, AUDIO_SEAL_FROM, SAMPLE_WEB_REVIEW_REMOVED_FROM, SAMPLE_MANIFEST_FROM, DETERMINISM_GATE_FROM, PRODUCTION_CATALOGUE_FROM, PROOF_FROM, FINAL_GATES_FROM, X7 release key, RULE_EFFECTIVE_* | **Deleted** with the stage-rule engine (step 8). They only parameterise seal bindings and attestations; the seal is removed (clause 7). | 7 |
| `_era_reached()` and the "face-era"/"receipt-era" content shapes | Deleted | 7 |
| Library-version pin sealed into the record | Deleted. The commit sha in git is the version. | 3, 7 |
| `validate_shotlist.py` >=13 BarChart ban and >=14 superseded templates | **Deleted** (V14). A removed template then fails the unknown-template precondition. | 4 (zero-yield, era-only) |
| Validator >=14 licence completeness | **Always on** for open packets (V3: a missing licence fails) | 2 |
| Validator >=15 designated claim mode, claim coverage | **Always on** (V4, V5) | 1 |
| Validator >=15 banned-claims excuse split | **Deleted**; V6 is advisory and needs no excuse | 2, 4 |
| `spec_parity_check.py` `PARITY_FROM_EPISODE = 15` (:75) | **Deleted**; blocking always (C3 subordinate) | 4 (E14 retro catch, E15 PASS) |
| `render_chunks.py` `DETERMINISM_BLOCKING_FROM_EPISODE = 15` (:683) and the creation-date branch | **Deleted** with the determinism check | 4, 5 |
| `youtube_upload.py` >=15 catalogue step | The catalogue append becomes plain post-upload bookkeeping, no gate, no era | 2 |
| `front_audio.py` cap 5 before E11, 1 from E11 | One constant `1`, no branch | 3 |
| `catalogue_check.py` state machine queue / in_production / published | `in_production` state deleted; "the episode being built" is the packet's own id | 7 |
| Closed-packet split | **Kept, and it is the whole mechanism.** It generalises as far as the era rules go: every "which rules apply to this packet" question has one answer. | 6 |

**How the sealed E11-E15 records stay verifiable.** `closed-packets.json` gains one field per entry, `packet_tree`: the git tree hash of the packet directory (`git rev-parse <commit>:<dir>`). That is the single hash for a closed packet. Verification is one `git rev-parse` comparison, with no seal code. The old state-record fields (`state_sha256`, `prev_digest`, `record_hmac`) stay in the files as inert bytes. This also covers E15: its full_render record was never sealed, so a seal-chain verifier could not pass it, but a tree hash can.


## D. Seal removal plan

Work from the register's 19 table rows. "Survives" means a narrow test or helper, not a seal.

| # | Piece | Fate | Replacement / reason |
|---|---|---|---|
| 1 | Episode-state self-hash seal (`state_sha256`) | **Deleted** | Git commit of the record |
| 2 | Receipt/chain binding (`prev_digest`, date ordering) | **Deleted** | Git history orders commits |
| 3 | Artifact hash-binding per stage | **Deleted**, except the film | One film hash (below) |
| 4 | Hash-bound sub-bindings | **Deleted** | The text-lock/narration hash is one comparison inside the synthesis spend guard (below); D12/D13/D14/D15/D16 sub-bindings go with their rules |
| 5 | Tool-hash staleness binding | **Deleted** | The freeze (clause 3) plus git. Closed packets already exempt (register §8's own merge pair) |
| 6 | Seal gate functions (`verify_stage`, `record_stage`, `verify_previous`, `discover`) | **Deleted** | `release_check()` at publication only. Consumers rewired in step 7 |
| 7 | HMAC signing, `seal_key.py`, key file | **Deleted** | Provenance of a record is the git commit that holds it |
| 8 | verify-and-sign bridge (both copies) | **Deleted** | Keyless hosts simply commit or push their plain record |
| 9 | Preflight record self-hash | **Deleted** | The record is plain JSON; the render does not depend on trusting it (below) |
| 10 | Render-path self-hashes | **Deleted**, except `inputs_sha256` as a cache key | A cache key is not a seal. A bad chunk fails `final_gates` |
| 11 | Dispatch/rollup self-hashes | **Deleted if** a grep shows only batch/golden drivers use them | Not on the release path. `dispatch_runner.py` and `run_rollup.py` were not read by me; step 8 greps first |
| 12 | Package record | **Self-hash deleted**, record stays as a plain manifest | |
| 13 | Adjudication machinery (`adjudication.py`, `adjudicate_run_record.py`, `render_gate_ruling.py`, `council_roster.json`) | **Deleted** | Only C5 blocks, and it has no release path. `youtube_upload --ruling` is deleted too |
| 14 | Gate-outcome hash bindings | **Deleted**, except `final_gates` emitting the film hash | |
| 15 | Verdict vocabulary (`check_runner.py`) | **Survives, reduced** | PASS / FAIL / INCOMPLETE is the fail-closed semantics every category test needs |
| 16 | Narration alignment seal | **Survives as a test**, not a seal | The re-derivation from narration + ASR is the C4 input check. The self-hash is dropped |
| 17 | Exceptions register | **Deleted** | W1-W4 are all on closed packets (E1, E6, E11; verified in `exceptions-register.json` and `closed-packets.json`). Git keeps them. No waiver concept remains |
| 18 | Packet overrides | **Deleted** | Existed only to excuse staleness (row 5) |
| 19 | Completion markers | **Survives, untouched** | Used by golden/batch drivers, not the release path. Out of scope |

**Single hash, concretely.** The one hash is the sha256 of the delivered film.
- **Stage records:** plain files committed on the episode branch. The existing `docs/ledger/<branch>.md` (RULES C12) is the narrative.
- **Preflight record:** `preflight.json`, plain, with the code commit sha it ran at. For render-safety, the render driver runs the blocking category tests inline on its own inputs at render start, so it never has to trust a record. If the timing proof in step 6 shows this costs too much on the critical path, the fallback is one comparison, `inputs_sha256`, which `render_chunks` already computes. I do not know the inline cost; the step 6 proof measures it.
- **Keyless hosts (box, Actions):** run the same code and push a plain run record. No signature is required, because the release check never asks for one.
- **Adjudication, exceptions, overrides:** deleted, as above.
- **`release.json`** (committed in the packet): `{film: {sha256, path}, cold_pass: {verdict, film_sha256, by}, owner_view: {approved, film_sha256, date}, final_gates: {verdict, film_sha256}, categories: {c1..c4: {verdict, commit}}}`.

**Publication route (delivery safety).** `youtube_upload.py` today consumes the seal for "upload hash = sealed deliverable hash". In the end state the route computes sha256 of the exact bytes it uploads, once. It refuses unless that value equals `release.json.film.sha256`, `final_gates.film_sha256`, `cold_pass.film_sha256` and `owner_view.film_sha256`, and `release.json` is committed at HEAD with a clean packet tree. This is the one binding with a delivery-safety job. It is kept and made smaller: one string compared four times, no signatures, no waivers.

**Why the E15 Gate 5 refusal becomes impossible by construction.** It had two causes (register §9.7).
1. *Unsigned box run record.* There is no signing step anywhere, so a keyless host cannot be refused for the lack of a key.
2. *F7 unsatisfiable under the QC waiver.* C6 has no waiver and no tool-dependent branch. Its predicate needs only the film hash and two records that a human can always write: a cold pass (Gemini QC or the owner) and the owner's viewing. A budget-capped QC tool cannot make the predicate unsatisfiable, because the owner can record the cold pass themselves.

The release check also depends on nothing outside the packet and the file: no key file, no register row, no tool-hash receipt.

**Synthesis spend guard.** `front_audio.py` refuses to synthesise unless `text-lock.json.sha256` equals the narration file's sha256, and the take cap constant is 1. This is a deliberate small survivor, justified by K06/C15 (text locked before provider spend), not by the seal. Without it the seal's text_lock check disappears and there is no check before spend.


## E. Staged steps

Every step lands between episodes, keeps production working, and is reversible by `git revert` because all deletions live in git. Closed packets are never modified or judged by new code. A "scratch replay" copies a packet into a temporary directory, runs the tool there, and compares the output to numbers already recorded. It writes nothing to the packet, and `git status` plus the packet tree hash are checked before and after.

**Step 0. Close the shipped packets and start the ledger.**
- Change: append E13, E14 and E15 to `closed-packets.json`; add `packet_tree` for every entry (E1-E15); add a CI check that each closed tree hash is unchanged. Create `docs/ledger/yield-ledger.md` from the register's §2.6 and §8, using the T1/T2 definition in A.
- **Precondition to confirm:** E15's publication status. The register says it "closed on the archive pattern". If E15 is not published, its packet stays open and Step 1's replay of it is the proof that it still passes.
- Deletes: nothing.
- Must not break: the CI ledger self-check (`episode_state.py check` over every recorded stage).
- Proof: the self-check output before and after is identical; `git rev-parse <closing commit>:<dir>` equals each recorded `packet_tree`; `git log -1 -- <dir>` for E1-E12 matches their closing commit.

**Step 1. Category map, inline blocking set, validator tier.**
- Change: add `release_contract.py` and the `CLASS` table; tag validator violations with `check_id`; the preflight runs every layer and blocks only on `blocking_failures`; the render driver calls the same function.
- Deletes: `lean_contract.py`; the `advisory` record section; `face_advisory_covers`/`zoom_advisory_covers`; `FOCAL_AUDIT_STAMPS`; the duplicate literals in `still_preflight.py`; the stop-on-failure flow.
- Must not break: the render's acceptance of E15's real record, and the seal's D6 trust path (still alive).
- Proof (replay of the E15 packet): the blocking set returns PASS; advisory findings come out as validator 5, face 57 (56 + 1 incomplete), zoom 17, the counts recorded in DECISIONS (the E15 entries). Negatives on scratch copies: a word-sync FAIL blocks, a missing category verdict blocks, a malformed face input does not. Port the 14 + 5 `LeanReleaseContract` tests. Mutated-input run proves each structural precondition stops the manifest build.
- Risk: `still_preflight.py` is receipt-bound. That is why Step 0 closes E13-E15 first.

**Step 2. Era removal in the checkers.**
- Change: all open-packet-always-on per section C (validator, spec-parity, `front_audio.py` cap constant, `youtube_upload.py` catalogue as bookkeeping).
- Deletes: every `episode >= N` branch outside the seal; the BarChart/superseded-template ban (V14); the banned-claims excuse split.
- Proof: E15 replay is unchanged from Step 1; the validator and spec-parity negative suites pass; a grep for `FROM_EPISODE` and `_era_reached` outside `episode_state.py` returns nothing.

**Step 3. Retire the zero-yield and falsely-firing checks.**
- Change: remove window gates, audio denylist, stills pack, band-fit, check_render D, determinism (F9), `final_gates` sync_offset, and the retired consumer-less tools (U1-U6, U8) with their suites.
- Deletes: `window_gates.py`, `audio_denylist.py`, `build_stills_pack.py`, the band layer and its callers, `docpage_readability.py`, `small_speaker_check.py`, `unexpected_text_scan.py`, `golden_diff.py`, `quota_guard.py`, their `*_negative_tests.py`, the D12/D15/F8 machine rules' consumers.
- Must not break: music pick, which keeps `music_bed.py`.
- Proof: a grep shows no importer of any deleted module; the E15 replay's blocking verdicts are unchanged; the remaining suites pass.

**Step 4. One word-sync oracle.**
- Change: acoustic onsets become the single reveal-time test; the stamp-based pairing and the validator's reveal-vs-anchor leg go; assembly merges into the validator coverage/tiling test.
- Deletes: stamp-based pairing in `word_sync_audit.py`, the `narration_assembly` layer, the validator's reveal-timing leg (V15).
- Proof: **tool regression, not a re-judgement of a closed packet.** A scratch replay on the E14 sealed shotlist plus its real master must reproduce the recorded 41 violations over 939 reveals (DECISIONS 3040). A scratch replay on E15 must return PASS. Do not run this step unless the E15 master-locator INCOMPLETE (DECISIONS 3255) is confirmed fixed.

**Step 5. Render integrity: one blocking tool.**
- Change: `final_gates.py` flash leg to advisory; bitrate floor to shadow; `check_render.py` marked wholly advisory (exit 0 always, findings reported).
- Deletes: sync_offset, the check_render exit-1 paths, the adjudication call sites in `check_render.py`.
- Must not break: the collapsed-timeline catch (frame_count, av_parity).
- Proof: a collapsed-timeline fixture built from E15's recorded numbers (video 200.26 s against 593.39 s of audio) still FAILs; E15's real film passes the blocking legs; `check_render` on E13's recorded failures now reports without blocking.

**Step 6. The release route (added alongside the seal).**
- Change: `release.json` plus `release_check()`; `youtube_upload.py` computes the one hash and compares it four times; `--dry-run` or an injected fake uploader for tests; the render driver runs the blocking set inline at start.
- Adds: about one small module and one record file. Deletes: nothing yet (the seal still works).
- Proof (replay of E15's Gate 5 inputs): with the unsigned box record and the QC waived, `release_check()` accepts once a cold-pass record and an owner-view record name the film hash. Negatives: one flipped byte in the film refuses; a missing owner view refuses; a mismatched cold-pass hash refuses. Time the inline blocking set on E15's inputs and record the minutes in the yield ledger. If it exceeds the critical-path budget, switch to the `inputs_sha256` fallback.

**Step 7. Rewire every seal consumer.**
- Change: `youtube_upload.py` (full_render/final_package), `publication_step.py`, `script_locks.py`, `audioflow/workflow.py`, `stage_preflight.py` and `front_audio.py` stop calling the seal; `front_audio.py` gets the text-lock hash comparison.
- Deletes: only call sites.
- Proof: `test_youtube_upload`, `test_front_audio` and the publication-step suite, rewritten for the new route; the 2-take negative on `front_audio`; Step 6's E15 replay repeated end to end.

**Step 8. Delete the seal stack and the stage-rule engine.**
- Deletes: `episode_state.py` (both copies, 9,361 lines), `verify_and_sign_run_record.py` (both), `seal_key.py`, `adjudication.py`, `adjudicate_run_record.py`, `render_gate_ruling.py`, `council_roster.json`, `docs/exceptions-register.json`, packet overrides, the dispatch/rollup/package self-hashes (after the grep in D row 11), `scripts/test_episode_state.py`, the ledger self-check in CI, and the 37 attestation rules (STAGE_RULES.md marked Superseded); RULES.md edits per section F.
- Proof: a grep shows no importer of `episode_state`; CI is green on the kept suites; the `packet_tree` check passes for E1-E15; a full scratch replay of E15, from preflight to release dry-run, passes.

**Acceptance after Step 8 (the next episode's production run).** E16 produced on the lean path. If it fails for a reason the new code caused, revert the last step. That is the one proof that cannot be done on a closed packet.

## F. Contract amendment proposals

None for a seventh category. Three notes the owner should see:
1. **Clarification of C03 (not a category).** One line saying clause 2 defines the class (advisory unless in a category) and clause 4 governs deletion or alteration. Without it the two clauses read as a conflict.
2. **Calibration against shipped episodes (clause 4/5 vs clause 6).** "Pass every shipped owner-approved episode" cannot be satisfied by re-judging closed packets. I propose it be read as "using the verdicts already recorded when the check last ran on them, plus shadow runs on the next N open episodes". A clarification, not a new rule.
3. **Photosensitivity (not proposed, owner decision).** The flash check is the only viewer-safety measure. It fired E11-E14, always on a transition artefact, so under the contract it goes advisory. If the owner wants viewer safety to block, that is a seventh category and needs its own evidence.

## G. Deliberately not built

- No second hash, signature, key, or "light seal" for records. Git is the provenance.
- No waiver or adjudication path for any blocking test. A false blocking FAIL means recalibrate between episodes (clause 5), or fix mid-episode if it blocks delivery (clause 3).
- No new check, no promotion of any advisory check (check_render B is the first candidate, and only after a ledger escape).
- No per-check hash binding of tool versions. The freeze plus git covers it.
- No migration, re-sealing or re-judging of closed packets. They get one tree hash and nothing else.
- No era successor (no "format version" key). If a rule must differ between open packets one day, that is a new decision, not infrastructure now.
- No audio, band or determinism replacement for the retired checks.
- No attempt to repair the red test estate (54 failing of 173 suites per the register). I delete suites for deleted code and leave the rest to the backlog.

## Limits of this design

- **Line citations:** I verified `lean_contract.py` against the pack's blob id (`2084ad9d…`) and its lines 36 and 42-43. Every other code claim comes from the register, `closed-packets.json`, `exceptions-register.json` and `RULES.md` (all matched to the pinned commit) or from the DECISIONS extract. I did not read `validate_shotlist.py`, `still_preflight.py`, `episode_state.py` or `youtube_upload.py` (implementation). I did not receive `src/` or the second batch of wiring files. The steps' proofs are written so a wrong assumption fails loudly, but anything touching those files should be read first.
- **No per-check firing data** exists for the 33 validator internals.
- **Inline preflight cost** and the **builder's rejection of structural errors** are unmeasured assumptions, tested in Steps 6 and 1.

