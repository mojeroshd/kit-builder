> Historical record: migration red-team evidence pack, 2026-12-10; active rules are in docs/RULES.md.

# Placement audit synthesis — 2026-12-09

Two audits of CHECK_REGISTRY placement (main @ e9376e4), run the same day:
- In-house: `kit-wt-registry-audit` run — 97 entries, 82 correctly placed, 8 flagged, 7 arguable.
- External (owner's GitHub-connected agent, from the «#» prompt): agrees the registry is not yet a reliable count of actual blockers; category_report is not consumed by production; the true blocker count is UNVERIFIED.

## Agreement (both, executed)
- The face/zoom family is wrongly advisory: layer.zoom_framing, layer.face_overlap, focal_face.face_in_frame (geometric branch), focal_face.focal_face_proximity, focal_face.face_box_shape (evidence branch). All belong to design_framing as deciding members. Viewer-visible.
- final_gates.flash decides/blocks against the owner's 2026-11-30 ruling (report-only, topic closed) — must become report-only or decide only on a frame-confirmed defect.
- stage.f8_stills_pack_review: role advisory vs seal-required contradiction; it is a review-record requirement, not final-film viewing.

## External found more in the wrongly-blocking direction (in-house called several of these arguable or missed them)
- preflight.audio_denylist → advisory (sound-selection rule; the horn ban is an owner ruling, not one of the six facts).
- preflight.endcard → advisory for the queue-policy verdict (next-topic promise is channel policy, not a film fact).
- validator.endcard_position → advisory (sequence/count policy).
- validator.barchart_ban_superseded → advisory for the categorical ban; blocking only for an independently established visible defect.
- validator.asset_existence → split: no-repeat alone advisory; missing/unbound evidence blocking.
- validator.complexity_budgets → split: count threshold alone advisory; blocking only for an established visible/timing defect.
- check_render.e_photo_motion_floor → advisory (stylistic floor).
- stage.d12_samples_measurement → advisory (sample-deliverable compliance, not a film fact).
- stage.d16_fresh_eyes_factual → MISDESCRIBED in the registry: recorded as a final-film pass; the consumer requires the record on the scene-SAMPLE artifact. Advisory as a sample-review requirement; the final-film factual pass stays blocking.
- stage.v1_voice_synthesis_take_count → advisory (production method, not a release fact).
- stage.a4_proof_narration → advisory (spelling/grammar independent of claim binding and word-sync). NOTE: coordinator's standing position was A4 stays blocking, proposed subordinate under claim_binding; the in-house audit left it arguable with the deciding question "the film's words are this text's words". UNRESOLVED — settle at the authority stage by yield evidence, not vote.

## Disagreements to settle by executed proof at the authority stage
- tool.catalogue_check: fact agreed (its verdict gates visibility on the publication route, mandatory from E15). In-house: blocking is correct. External: advisory — catalogue reconciliation is not one of the six release facts. Deciding question: is a publication-route visibility gate a "release blocker" under the contract, or a post-release channel operation?
- stage.d15_asset_mix_cap: in-house said if it blocks it belongs to design_framing (the text-backing "wallpaper" mix is viewer-visible; owner caught it watching E7/E8). External: advisory — an editorial runtime cap is a proxy, not a framing defect. Deciding question: does the cap measure a defect itself, or a correlate?
- tool.quota_guard: external notes dispatch_runner DOES consume it (registry says no production consumer); whether any current stage/seal/render/upload depends on that route is UNVERIFIED.

## Third audit (second external, owner-uploaded 2026-12-09, `Lean_release-check_placement_audit.md`)
10 flags at the same pinned commit; lifecycle executions UNVERIFIED (honestly marked). Confirms: face_overlap, zoom_framing, face_in_frame, focal_face_proximity (all → design_framing blocking), F8 → advisory, V1 → advisory, A4 → advisory, D15 → advisory (now BOTH externals against the in-house design_framing reading — the cap is a proxy aggregate, not itself a release fact; weight shifts to advisory), catalogue_check → advisory under the contract (registry/runtime match, contract violation — same as external #1).
- REFINEMENT on D16: not advisory — MISLABELLED. It binds to scene_sample, not the final film, but its factual findings are claim facts and viewer-visible; correct placement is claim_binding, still blocking. Sharper than external #1's advisory call; adopt as the working position for the round, subject to executed proof.
- Silent on flash, face_box_shape, audio_denylist, endcard family, barchart ban, complexity, motion floor, D12 — a narrower violation test, not a refutation of external #1's flags. Flash is decided by the owner's 2026-11-30 ruling regardless.

## Fourth audit (third external, forwarded 2026-12-09)
18 flags; totals reframed: 79 distinct blocking (focal family counted once at preflight.validator) vs 85 per-entry; 73 after its corrections. Confirms the structural fact: nothing consumes CHECK_REGISTRY/category_report — the registry is a description, not an authority.
- Agrees: zoom/face family → blocking; A4, D15, F8, D12, V1 → advisory; catalogue → advisory under the contract; flash → advisory per the owner ruling; endcard → advisory.
- NEW label-level flags (blocking right, category wrong): validator.rendered_string_audit (claim_binding → render_integrity/design_framing; judges internal-text leaks, compares no claim); validator.template_caps_totals (claim_binding → design or None; blocking must be re-derived — in-house had this arguable/split, convergent); validator.dual_resolution (design_framing → render_integrity; blocking stays).
- NEW question: parity.film_parity_check sits shadow with "no baked-in floor, no production consumer" — but the floor WAS set on 2026-12-09 and the Actions route is live from E17. Its placement must be decided in the round against that new fact (conditional in this audit, UNVERIFIED).
- check_render.d_highlight_proof → advisory until it has a true-positive record (in-house: arguable, placement-vs-calibration; convergent).
- DISAGREEMENT between externals: preflight.audio_denylist — external #1 said advisory; this audit says blocking stays, only the category is wrong (narration content). Settle in the round.
- Its big UNVERIFIED — the seal (episode_state.py unreadable in its environment; it worried the seal might NOT excuse the layers, the opposite defect) — is settled by the in-house audit's executed evidence: E16's scene_sample seal recorded face_status FAIL and passed under the advisory marking, and still_preflight/render_chunks consumers were read in code. The seal DOES excuse them; the defect is as recorded.

## Fifth audit (fourth external, forwarded 2026-12-09)
Read-only, executed nothing (honestly marked). Read the seal's consumers in episode_state by name — confirms the seal excuses both layers, matching the in-house executed evidence.
- REFINEMENT of the headline fact: the zoom/face layers' FAIL/INCOMPLETE *findings* never block, but the layers can still block in four absence/inconsistency ways (missing layer verdict from E15, stale tool hash, a marking that does not cover the record's own sections, writer-soundness failure). Recomputed consumer totals: 87 per-entry / 81 deduplicated, vs the registry's 85 / 79. "Never blocks" in the registry is imprecise — verdicts are excused; absence is not.
- NEW disagreement: check_render.* (A–K) — registry says blocks_today=True, but an ADJUDICATED outcome is not in the run-blocking set; which sections carry standing adjudications is unknown. (Note: the adjudication path was separately hardened on 2026-12-03 after the red-team proofs; its placement semantics still need this reconciliation.)
- Agrees: D15/F8/V1/D12 → advisory; flash → advisory per the owner ruling; endcard + audio_denylist → advisory or reclassify; D16 mislabelled (binds at scene_sample); highlight proof → retire or demote under the yield rule.
- A4 nuance: "possible contract-amendment case, since the narration text surfaces in captions" — the captions surface is the strongest argument for keeping A4 attached to a category; record beside the deciding question.
- Catalogue framed as "needs an owner ruling": agreed — it is a contract-interpretation question (publication-route catalogue integrity vs the six facts), to be put to the owner with a recommendation at the round, not settled by audit weight.
- window_gates: category-label question (several legs are design/sync timing, not render integrity).

## Sixth audit (fifth external, forwarded 2026-12-09)
Narrowest lens (registry-vs-code truth, static read only): confirms the two layers as the only certainly wrongly-advisory; D15/F8 as role↔code DISAGREEMENT (blocks_today honest, role label wrong) rather than wrongly blocking; catalogue fully correct under its lens (it does not apply the contract-fit test — the owner-ruling question stands as recorded). Counts consumers blocking the same 85 the registry claims (differs from audit #5's 87 by counting basis). No new defect class. The audit set is closed — six audits converge on the core; remaining items are the round's recorded deciding questions.

## Seventh audit (sixth external, owner-uploaded `Lean_Contract_Placement_Audit.md`, read in full)
The strongest of the set — executed predicates, 13 placement-error rows. New or sharpened:
- **C1 LIVE INCONSISTENCY, executed:** still_preflight.py:576-577 keeps a private copy of the stamp list and tests by plain substring (line 626); lean_contract uses the anchored regex. Proven input: `gone (focal/face audit).jpg` → writer True, consumer False — the writer can produce a record the seal refuses. This is the fix-round-2 DECISIONS residual, with the harm direction proven (false block, not false excuse). Root fix is the already-queued structural-kind change; now with a proven case and an exact failing string for the adversarial corpus.
- **B6 documentation contradiction:** DECISIONS.md:3277 states malformed face-box shapes "carry no stamp"; validate_shotlist.py:360 stamps exactly that finding. The record is wrong, not just the code.
- **C3 D16 sharpened:** the cold factual pass binds to scene_sample (hash-matched to the 540p sample); the registry's "on the final film" is false. QUALIFICATION from our own records: F7 does bind a cold-review record at the full_render seal (E16's seal attempt was refused naming F7 missing) — so "no gate anywhere" overstates it; but episodes close on the archive pattern, not that seal, so on the route actually used the final-film pass is process-enforced (the coordinator runs it), not machine-enforced. That gap is real and belongs to the round.
- **C2 D12 — opposite verdict:** assign render_integrity and KEEP blocking (the sample's measured conformance is that stage's render-integrity fact; only the empty category is the defect). Against externals #1/#4 (advisory). Genuine disagreement for the round.
- **Highlight flag weakened:** §4 proves the registry's "fired-but-always-false" note is STALE — v2.12 rewrote the oracle. Audits #1/#4 relied on that note. The stale note is itself a registry-accuracy defect; the demote/retire flag does not stand on current evidence.
- A4 (B4): "cannot stay category=None and blocking" — assign by decision (captions surface) or demote; same deciding question, sharper framing.
- Catalogue (C4): keep blocking; record the carve-out explicitly or assign a category by decision. Consistent with the owner-ruling disposition.
- Corrected totals after placement-only fixes: 83 entries / 77 surfaces (5 demotions, 3 promotions, 2 scope fixes).

## Eighth audit (seventh external, `placement-audit.pdf`, read; executed end-to-end with the real preflight, real YuNet, and the real E16 record)
The deepest execution of the set. Materially new:
- **F7 is hollow (executed):** stage.f7 checks only that the word ACCEPTED or REJECTED appears. A review accepting a wrong on-screen year and a false EndCard promise, marked "NOT fixed", seals with no errors. Category 6's content half is advisory in practice. F8 likewise passes on an accepted "face cropped off, not fixed" record (presence only).
- **Stamp escape STILL OPEN end-to-end (executed SP1):** `asset file missing on disk: {f}` with pool file `gone (focal-face audit)` is excused at preflight, render AND seal — a licence_record deciding fact (validator.asset_existence) waived by a filename, because the finding ends with echoed raw data matching the anchored shape. Second form: a caption "TODO (focal/face audit)" → advisory at the writer. The structural-kind fix is no longer a hardening nicety; it closes a live escape. Corpus entries: both strings.
- **E16 Gate 5 triage gap (from the branch's own record):** the self-review viewed only shots with ≥3 findings; shots 08, 24, 42 (3 zoom findings each, incl. FACE_OUT_OF_FRAME) are not in the viewed list, and every EYE_TARGET-only shot (11, 28, 39, 43, 45, 54) was never viewed. The coordinator's "no finding survives" conclusion was therefore under-evidenced. Owner's eye caught what the triage skipped. Recorded as a coordinator error, not a machinery error.
- **Registry incomplete as an inventory: ≥17 unregistered production blockers** (episode_state: X5 :8054, X7 :8234, voice alignment :7511, text_lock evidence :7908, TTS journal/repair log/repair count, backfill, 19 topic-marking refusals; youtube_upload: rights_status silently passing with no asset list, QC block passing INCOMPLETE, repair_note, 16:00 slot; render_chunks join/bitrate refusals UNVERIFIED). The earlier red-team's "no fifth missed check" was UNVERIFIED-exhaustive and is superseded.
- **No test enforces the contract:** 12 None-category entries block while the registry suite passes; category_report({'tool.catalogue_check':'FAIL'}) reports nothing while the upload exits 2.
- **Self-waivers inside the judged artifact (executed exit 0):** fidelity_adjudications, asset_override, plate_treatment let the shotlist waive its own rules with no register row or signer.
- **Identity gap (executed):** claim_coverage and licence completeness switch off silently when no episode identity engages; licence_allowlist admits the owner-decision string "renewal-era copyright not documented" with no exceptions-register row.
- Totals by its count: 83 can actually block (face_in_frame/face_box_shape marked True cannot stop anything); 12 block guarding none of the six; 5 viewer-visible defect classes with no blocking consumer.
- Also executed on E16's record: zoom FAIL 47 findings/22 shots (EYE_TARGET ×17, FACE_OUT_OF_FRAME ×11), face_overlap 63 — both excused on the record itself.

## Ninth audit (eighth external, `Lean-Release-Contract-current-main.md`, read in full; read-only, no independent execution)
Confirms the core: 97/85/79 counting, face_overlap + zoom_framing wrongly advisory, catalogue correction holds, registry not the authority. Finds ZERO proven wrongly-blocking and leaves A4 an UNVERIFIED candidate — narrower than audits #7/#8 because it did not execute the seal/stage paths those audits executed (D15/F8/V1/flash blocking stands on their executed evidence, not refuted here). One working rule worth keeping verbatim for the round (§9.1): a correct placement means the registry AND the consumer routing change together — metadata alone changes no production behaviour. **Audit saturation reached: nine audits, the core findings have not moved since the third; no further placement audit is needed before the round.**

## Convergence state after five audits
Settled by agreement + executed evidence: the face/zoom family returns to design_framing deciding; flash report-only; F8/V1/D12/D15 advisory (D15: two externals + this audit vs in-house — weight now clearly advisory); D16 relabelled to claim_binding, blocking (audit #3's refinement, uncontradicted); the registry's "never blocks" wording corrected per audit #5. Open for the round: catalogue (owner ruling), A4 (captions argument vs advisory weight), audio_denylist (advisory vs reclassify-blocking split between externals), highlight proof (demote vs retire — needs the yield ledger), parity check placement (floor now exists), check_render ADJUDICATED semantics, window_gates/rendered_string/template_caps/dual_resolution label fixes, quota_guard consumer question.

## Disposition
All items go into the between-episodes migration round (after E16 closes; E16 closed 2026-12-09 by owner approval). Nothing changes mid-production (E17 Gate 4 in flight; toolchain frozen). Placement is settled item by item with executed proof through the real consumers, per the standing rule — not by vote between the two audits.
