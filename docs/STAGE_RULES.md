# Stage hard rules — the operational checklists

> Operational copy, not a new source of rules. The canonical text of every
> rule below is its cited source; this file states no rule of its own. Where
> this file and a source disagree, the source governs and this file is the
> defect (docs/RULES.md, C38). Adopted by owner decision, 2026-11-20
> (docs/DECISIONS.md): the scattered standing rules are consolidated here as
> one short checklist per production stage, the machine-checkable rules are
> enforced by the episode-state gate, and production runs through that
> system only — no side scripts bypassing the plan/gate machinery.

How enforcement works:

- `[machine]` — the episode-state gate reads the value from the stage's own
  record entry and fails closed (`scripts/episode_state.py`, core
  `TOOLCHAIN/SYSTEM/scripts/python/episode_state.py`).
- `[attestation]` — not machine-checkable; the stage record must carry one
  attestation line per rule (`done`, or `na` with a reason), and the gate
  fails closed on a missing, extra or unexplained line. An attestation is
  a declaration by the recorder that the rule was satisfied — declared,
  not checked; the gate verifies its presence and shape only, never the
  underlying fact (audit 2026-11-22, finding 1).
- An `na` attestation is invalid for D6 and D12 — rules that state a
  count, a duration or a measurement — on entries dated on or after
  2026-11-23: such a rule can only be `done`, or `waived` on a register
  row. The E1 (2026-11-21) and E6 (2026-11-22) scene_sample D12 `na`
  entries are grandfathered as the documented old practice (audit
  2026-11-22, item M).
- From the post-E8 fix build (شورا decision, 2026-11-24;
  docs/DECISIONS.md), `na` is additionally invalid for X1–X7 and
  P1–P7 — rules whose subject cannot be inapplicable — on entries
  dated on or after 2026-11-24: such a rule can only be `done`, or
  `waived` on a register row. For every other rule, an `na` on an
  entry dated on or after 2026-11-24 must name a row of the
  exceptions register in its entry (the register row is the standing
  justification; a bare reason no longer suffices). Entries dated
  before 2026-11-24 keep the practice of their date.
- Rule applicability (effective dates, cutoffs, evidence binding)
  keys to the stage entry's FIRST seal time — the moment the entry
  was first recorded, stored immutably; re-recording a stage never
  moves it. The entry's declared `date` is a data field, checked
  against the seal: a declared date more than 24 hours earlier than
  the first seal is refused unless a row of the exceptions register
  records the backfill. The seal's git commit time cross-checks the
  claimed seal time. Entries first sealed before 2026-11-24 are
  grandfathered under the practice of their date (شورا decision,
  2026-11-24; docs/DECISIONS.md).
- Records created before 2026-11-20 carry no stage-rules marker and are
  grandfathered: their stages verify on existence and integrity only.
- Rule ids (T, M, X, V, D, F, P) are local to this file and exist so the
  gate and the record can name a rule in one token.

Release authority (flip, owner ruling 2026-12-10; docs/DECISIONS.md, THE
FLIP): from Episode 18 the six release categories — claim/source
correctness, per-image permission, design-time framing, word-sync on the
sealed narration, film integrity, final viewing — plus preconditions and
carve-outs decide release, recomputed on the exact film bytes with an
independent cold pass and the owner's approval bound to the film hash.
The nineteen former blockers named in that entry are advisory from
Episode 18: they still run and report, they do not block, and where one
of them appears below (D15, F8, F9, V1's count) its line states the
advisory force for flip-era entries; the old seal decides nothing new
and a Gate-5 ruling cannot substitute for the recompute. Entries sealed
before the flip keep the form and force of their date; closed pre-flip
packets verify hash-only.

Cross-stage rules, enforced by the state-record mechanics themselves rather
than by attestation: read the recorded lessons, decisions and rules for a
stage before designing any method for it (docs/DECISIONS.md, 2026-11-20);
record every stage in the episode's one hash-bound `episode-state.json` —
work without the record is off-pipeline and invalid (AGENTS.md); run the
five gates as recorded internal checks, bind the owner's final-viewing
approval to the exact film hash, and seek owner approval otherwise only
for the sensitive list — deleting a video, the channel or a GitHub repository, or a
blocker unsolvable after genuine search (docs/RULES.md, C16); stop on an
HTTP 401/403/429 provider error and report the verbatim message
(docs/RULES.md, C18).

Gate-file integrity (owner decision, 2026-11-22; docs/DECISIONS.md):
any change to this file, to `scripts/episode_state.py` or its core
module (`TOOLCHAIN/SYSTEM/scripts/python/episode_state.py`), or to the
Frozen Format limits, validators, negative tests or goldens lands in a
commit that touches nothing else; the commit message carries the
five-move summary — threshold moved / test made easier / checker
silenced / work unfinished / exception appeared, each answered yes or
no with one line; and a loosening never shares a commit with the work
it unblocks.

## Topic (state stage: topic)

- T1 — Pick a source-backed investigative money-history topic whose documented US connection is central, not peripheral. [attestation] Source: docs/RULES.md [K23]; docs/CHANNEL.md.
- T2 — Open the claim ledger with the brief: give every claim its source quotation, document and page; record unsupported claims as gaps. [attestation] Source: docs/RULES.md [K03].
- T3 — Label every input's origin honestly (`native_collection`, `owner_supplied`, `gemini_youtube_url`); never present an owner-supplied input as native. [attestation] Source: docs/RULES.md [K04].
- T4 — Preserve exact source entity names and roles; where sources conflict, record a gap instead of silently choosing. [attestation] Source: docs/RULES.md [K19].
- T5 — Update the series catalogue (docs/series-catalogue.json) at this stage: when the episode's topic is committed, its topic leaves the queue (a topic committed out of order moves to the queue head, so the head is always the next episode in production); at publication the episode is appended to `published` in order. The maintenance act is attested here; its consequence is machine-enforced at Gate 4 by the still_preflight EndCard layer, which reads the record — not the episode's own outputs — and refuses a card that names a published topic in any field (kicker, title or subline, on any template) or a NEXT card that fails to name the queue head's card_title or names the in-production episode's own topic; the layer binds the catalogue's SHA-256 into the preflight record, and the seal requires the zoom-framing / EndCard bindings (layer verdicts, receipt-tool hashes, catalogue hash against the canonical catalogue) for scene_sample entries dated on/after 2026-12-05. [attestation] Source: docs/DECISIONS.md, 2026-12-04 (root-fix gates; gate repair round); TOOLCHAIN/FROZEN_FORMAT_V1/tools/endcard_check.py.

## Comparison (state stage: comparison)

- M1 — Fetch competitor transcripts (top videos for the target query; no three-video cap, owner order 2026-12-10) by agent retrieval and record origin, method, retrieval date and exact-file SHA-256 for each; involve the owner only when retrieval actually fails. [attestation] Source: docs/RULES.md [K25]. Audit finding 1 (owner order, 2026-12-10): from episode 18 the comparison seal additionally machine-checks the packet — a typed transcript artifact (transcripts/manifest.json typing a transcript with origin/method/date/SHA-256, hash-true to the preserved bytes, or a transcript provenance document of the same shape) AND a comments artifact (comments.json/comments.md, or under evidence/) must stand in the packet, or an exceptions-register row waiving M1 for this record's comparison stage must exist; the seal refuses otherwise. Earlier episodes (closed packets E11–E17 included) are never re-judged under this check.
- M2 — Record the comparison as content — covered angles, gaps, omissions, competitor errors and our truthful treatment difference; never treat titles or tone as the comparison. [attestation] Source: docs/RULES.md [K05].
- M3 — Finish and record the comparison before any Text Lock is recorded. [attestation] Source: docs/RULES.md [K25]; AGENTS.md (episode state record). WS5 (2026-12-10): machine-enforced; the attestation line is deleted from episode 18 (refused if present), earlier entries keep it.

## Text (state stage: text_lock)

- X1 — Record the independent story-craft review sheet before the lock: eight items, each PASS or FAIL with quoted evidence from the script; a bare tick is invalid. [attestation] Source: docs/DECISIONS.md, 2026-11-19 (story-craft review sheet); TOOLCHAIN/RULES/story_craft.md.
- X2 — Fix and re-review every FAIL and every independent-review watch item, or record an explicit waiver as a row in the Exceptions register (owner and expiry mandatory), before sealing the lock. [attestation] Source: docs/DECISIONS.md, 2026-11-19 (story-craft review sheet); docs/LESSONS.md, L353.
- X3 — Map every claim and number in the narration to the claim ledger; allow only declared roundings, verified against the precise sourced value. [attestation] Source: docs/DECISIONS.md, 2026-11-19 (declared roundings, option B); TOOLCHAIN/RULES/story_craft.md, sheet item 8.
- X4 — Bind a duration plan to the actual script; never stretch, pad or speed the narration to hit a duration target. [attestation] Source: TOOLCHAIN/RULES/story_craft.md (adaptive duration, v17).
- X5 — Verify every verbatim quotation in the narration as an exact substring of its cited source. [attestation] Source: docs/RULES.md [K03] (source quotation for every claim; mechanical form proven in the Episode 6 Stage 1 record). WS5 built the cited-source conversion (stage.x5_exact_quote, shadow); red-team landed 1 (2026-12-10): the attestation line STAYS demanded until that check decides at the flip — deleting it at E18 would lose coverage before the replacement decides.
- X6 — Follow the locked story format: the narration follows docs/STORY_FORMAT.md — eight sections in order, shares within the flex rule, no section skipped without a row in the Exceptions register. Applies to text locks recorded on or after 2026-11-22. [attestation] Source: docs/STORY_FORMAT.md; docs/DECISIONS.md, 2026-11-22 (story format locked).
- X7 — Declare every planned QuoteCard in the text_lock evidence as a 'quotes_plan' file (a JSON list of {text, source} entries); every planned quotation must be a contiguous passage of the locked narration, so a quote the narration does not speak fails at text lock, not at scene stage. The plan binding is required text-lock data whenever X7 binds the entry (its adoption date derives from the v2.10 release; there is no separate date trigger and no opt-in), and the declared passages are the quotations the gate verifies — against the locked narration here and against the source corpus under X5. [attestation] Source: docs/DECISIONS.md, 2026-11-25 (v2.10 fix round; lab F-QUOTE-1); v2.11 Class C, 2026-11-26. WS5 (2026-12-10): deletion REVERSED by red-team landed 1 (seventh verdict C): the attestation stays demanded from episode 18 until stage.x5_exact_quote decides.

## Voice (state stage: voice)

- V1 — Synthesize the locked narration in ONE planned main synthesis request: a single full take of the whole narration (owner standing rule, in force since Episode 11; docs/DECISIONS.md, 2026-12-02). The one voice cap is attempts: up to 10 whole-take attempts per episode, then rotate to the next Gemini key (docs/RULES.md [K06]); the record's `checks.synthesis_requests` is the main-take count (1 for a clean single take) and `checks.repair_requests` counts whole-take regenerations of a take carrying an acoustically proven defect — word/sentence splices are retired (owner ruling, 2026-11-22) — each repair logged with its defect proof and post-repair verification in the voice record referenced by `checks.repair_log`; never retry automatically beyond the cap, and a quota or rate-limit error stops and reports before any key rotation. From Episode 18 this count is advisory, not stage-blocking (flip, 2026-12-10); earlier entries keep the machine force of their date. Audit finding 5a (owner order, 2026-12-10): from Episode 18 the final_package seal stands only with the same typed F7 evidence — its entry carries `cold_review` {`file_sha256` equal to the full_render film hash it packages, `routes` (any independent route actually run), `triage_ref`, `triage_sha256`} — and the triage hash is mandatory in the typed artifact at both stages; earlier final_package entries are never re-judged. [machine] Source: docs/RULES.md [K06]; docs/DECISIONS.md, 2026-11-22 (voice method amendment), 2026-12-02 (single-take rule) and 2026-12-10 (THE FLIP).
- V2 — Deliver the whole episode in one flat, consistent voice style (a single style, or none); never vary style per section; allow only minimal inline bracket tags on individual words or sentences. [attestation] Source: docs/DECISIONS.md, 2026-11-20 (voice direction reversed); docs/LESSONS.md, L359.
- V3 — Use Gemini TTS with the channel voice (Charon) and `groq_whisper` alignment as the default route; use owner-manual audio only as an explicit alternative, never as an automatic fallback. [attestation] Source: docs/RULES.md [K07]; TOOLCHAIN/RULES/owner-audio.md.
- V4 — Bind the audio plan to the Text Lock receipt and to the request caps in code before any synthesis runs. [attestation] Source: docs/RULES.md [K06].
- V5 — Run the internal listening check (alignment verification and machine review) plus a listen-through at every section join, and record both before handoff export; a clean transcript diff does not clear a seam. [attestation] Source: docs/RULES.md [K06]; docs/DECISIONS.md, 2026-11-20 (voice direction reversed); docs/LESSONS.md, L359.
- V6 — Repair a proven misread by regenerating the WHOLE take (the narration is a single take under the single-take rule — V1; word/sentence splices are retired — owner ruling, 2026-11-22); never let ASR disagreement alone authorize resynthesis. [attestation] Source: docs/RULES.md [K22]; docs/DECISIONS.md, 2026-11-22 (voice method amendment) and 2026-12-02 (single-take rule recorded); docs/LESSONS.md, L358.
- V7 — Exclude ASR words with impossible timestamps from alignment, record each exclusion with its reason, and count excluded words as uncovered. [attestation] Source: docs/RULES.md [K26].

## Scene design and samples (state stage: scene_sample)

- D1 — Designate two or three hero moments in the design and give them disproportionate craft (parallax, atmosphere, scored music; no sound effects, S27). [attestation] Source: docs/DECISIONS.md, 2026-11-20 (lever 10).
- D2 — Carry the series motif: the period map returns and lights up the new region, and data appears in the consistent ledger card style. [attestation] Source: docs/DECISIONS.md, 2026-11-20 (lever 11).
- D3 — Show chains and flows as map flow; never use the two-big-black-boxes chain treatment. [attestation] Source: docs/DECISIONS.md, 2026-11-20 (map-flow standard).
- D4 — Use only licensed published content (PD, CC0, CC BY or CC BY-SA), period-accurate to about ten years, and never repeat an image within the episode. [attestation] Source: docs/RULES.md [S06].
- D5 — Credit external archival evidence on screen on its own shot; never display a Source credit for owner-supplied atmosphere art; never use AI images of real people, of real places presented as real, or of documents. [attestation] Source: docs/RULES.md [S23]; docs/RULES.md [S06].
- D6 — Hold every on-screen text fully revealed for at least its reading time: words ÷ 2.5 per second, with a floor of about 1.2 s. [machine] Source: docs/DECISIONS.md, 2026-11-20 (text-hold minimum); tag changed [attestation] → [machine] by the post-E8 fix build (شورا decision, 2026-11-24): the gate reads the hold from the preflight window-gate results bound into the stage record — the hold computation the validator already runs over the sealed shot list.
- D7 — Highlight exactly the spoken words and lines, on body text only — never chapter titles, running headers or whole-section bands — and set typography over busy backgrounds on a backing plate. [attestation] Source: docs/DECISIONS.md, 2026-11-20 (highlight rule tightened); docs/LESSONS.md, L356.
- D8 — Give each scene one explanatory job — initial state, meaningful action, readable payoff — with at least three labeled parts attached to the objects they name, understandable with the sound muted. [attestation] Source: docs/RULES.md [S25].
- D9 — Plant the next episode's question in the final ~20 seconds. [attestation] Source: docs/DECISIONS.md, 2026-11-20 (lever 12).
- D10 — Score the music to the story's tension arc from a written beat plan; never run one flat bed under the whole episode. [attestation] Source: docs/DECISIONS.md, 2026-11-20 (lever 13).
- D11 — Open cold on the strongest moment or question inside the first 30 seconds, and keep every frame moving: animate data and concepts instead of showing static tables or stills where motion can carry them. [attestation] Source: docs/DECISIONS.md, 2026-11-20 (levers 1–9).
- D12 — Stage the complete episode set once at sample time and run the full stage test set before the samples are reviewed; render three 20-second samples (beginning, middle, end) at 960x540 plus 1080p stills for text readability. The samples half is MEASURED, not attested (v2.12 item 6): the scene-sample record's `deliverable` block names the samples file by SHA-256 with its declared resolution, fps, frames, duration, episode duration and the three excerpt windows (beginning, middle, end), and the gate probes the file itself — 960x540, 30 fps, and a total duration equal to the sum of the three excerpt windows (60 s unless the middle window's cue snap lengthens it — E15's middle is 28.71 s over one unbroken cue, total 68.71 s; the seal judges the windows against the one implementation's recomputation from the recorded cues, never against a flat 20 s per excerpt) — and fails on any disagreement between the declaration and the measurement (E12's record declared 1920x1080 and was marked done; a declaration is not a measurement). The 1080p-stills half is measured by the stills/preflight machinery (D14). Applies to stage entries dated on or after 2026-12-04; earlier entries keep the attestation form. From stage entries dated on or after 2026-12-06 the samples are built by the ONE sample path (programme items (e)+(m)): the windows come from the single implementation (`sample_windows.py`) computed from the rule and the narration's cue boundaries — the builder cuts exactly its output and the seal recomputes from it — the samples are cut from the episode's FULL MIX (the builder measures the bed and fails closed on a narration-only file; owner rule, 2026-12-04), the build publishes the set atomically with ONE completion manifest last, and the deliverable block — generated from the manifest, never declared beside it — names the manifest as `completion_manifest` {file, sha256}; the gate consumes the manifest: it recomputes the windows from the cue spans the manifest records, binds the manifest's measured output hash to the deliverable, and cross-checks the manifest's cues hash against the bound preflight record's. [machine] Source: docs/RUNBOOK.md (sample-time full-set staging); docs/CHANNEL.md (operations); v2.12 item 6 remainder (D12 measurement); whole-system synthesis §2e/§2m (2026-12-05).
- D13 — REMOVED at this stage for entries dated on or after 2026-12-06 (programme item (m)): the sample-stage web cold review no longer exists as a step — do not route samples to external web reviewers, do not record a `cold_review` for a scene_sample entry (the recorder refuses one), and do not re-add the step. Across E13+E14 the sample-stage web reviews produced zero accepted defects; everything frame-changing came from the owner, the deterministic checks or the factual sweeps. The sample stage's review is the deterministic pre-cut checks (the stills-pack composition/quality checks and the preflight machinery), the D16 factual pass over the full packet, and the owner's viewing of the finished film. Web review is kept for the final film only (F7). Entries dated before 2026-12-06 keep the record form of their date; those packets are closed and verify hash-only. [machine] Source: docs/DECISIONS.md, 2026-11-22 (cold-review gate); whole-system synthesis §2m and docs/DECISIONS.md, 2026-12-05 (removal); the cold-review skill.
- D14 — REMOVED at this stage for entries dated on or after 2026-12-06 (programme item (m)): the stills pack's WEB review at the sample stage no longer exists as a step — do not route the pack to external web reviewers at this stage and do not record a `stills_review` for a scene_sample entry (the recorder refuses one). The stills pack is still assembled and measured by the deterministic stills/preflight machinery before the cut — that machinery is the sample stage's stills check — and the pack's web review binds at the final-film stage only (F8). Entries dated before 2026-12-06 keep the record form of their date; those packets are closed and verify hash-only. [machine] Source: docs/DECISIONS.md, 2026-11-23 (early-detection layer); whole-system synthesis §2m and docs/DECISIONS.md, 2026-12-05 (removal); the cold-review skill.
- D15 — Keep text-page flat backing at or under 40% of runtime: a pool text page (document) used as backing under any template other than DocPage counts as flat backing, a DocPage subject treatment does not, and the mix is read from the `asset_mix` section of the preflight record bound into the stage record the same way as D6 (a missing binding or mix is BLOCKED); the only exception is a row of the exceptions register waiving D15 for this episode's scene_sample stage. Applies to stage entries first sealed on or after 2026-11-24; from Episode 18 D15 is advisory, not stage-blocking (flip, 2026-12-10) — the mix still measures and reports. [machine] Source: owner ruling, 2026-11-24 (asset-mix gate); docs/DECISIONS.md, 2026-11-24 (asset-mix gate D15).
- D16 — Run the fresh-eyes factual viewer pass before the samples are delivered: an agent that did not build the episode reads the finished samples file against the intent records (locked text, claim ledger, series catalogue, production queue) and verifies every on-screen date, figure and name and the EndCard promise; the scene_sample entry carries `factual_review` {`file_sha256` equal to the stage artifact's recorded SHA-256, `routes`, `triage_ref`} with the triage-resolution hash-binding mechanism (the triage_ref must resolve to the real structured triage file; entries sealed by the current tooling also store `triage_sha256`). Applies to episodes whose TOPIC entry is dated on or after 2026-12-05 — the era keys to the episode's beginning, and the cutoff is the day after the pass became a required sub-step (2026-12-04), so E14 (topic dated 2026-12-04, in flight that day) and earlier are never retro-blocked. [machine] Source: the cold-review skill (fresh-eyes factual viewer pass, 2026-12-04); root-fix batch 2, 2026-12-04 (prose-only sweep row 3).

## Full render (state stage: full_render)

- F1 — Run the full render only after the internal gate-4 checks pass, with the recorded scene sample verified against the episode state. [attestation] Source: docs/RULES.md [C17]; docs/RULES.md [S29]. WS5 (2026-12-10): machine-enforced; the attestation line is deleted from episode 18 (refused if present), earlier entries keep it.
- F2 — Route the render through the guarded render entry point only; install nothing and fetch nothing from the network during a render. [attestation] Source: docs/RULES.md [S38]; docs/RULES.md [S40].
- F3 — Render in timeline chunks; verify, hash and upload each chunk to a prerelease before the next begins, subject to the K09 never-list while the repo is public (unreleased film never enters a public release — chunks stay local until the repo is private again); join the chunks by stream-copy concatenation. [attestation] Source: docs/RUNBOOK.md (full render, chunked path); docs/RULES.md [K09].
- F4 — Deliver the accepted bytes without re-encoding; keep the render deterministic. [attestation] Source: docs/RULES.md [S29]; docs/CHANNEL.md.
- F5 — Keep the lean-path check list closed: add no check without the owner's explicit approval. [attestation] Source: docs/RULES.md [S50].
- F6 — Review the moving video against the full channel rubric and the machine QC, and record that review; stills alone never pass this stage. [attestation] Source: docs/RULES.md [A15]; docs/RULES.md [S29].
- F7 — Deliver the full render to the owner only with a recorded independent cold pass over the exact delivered file and the owner's final-viewing approval bound to that file's hash: the stage entry carries `cold_review` {`file_sha256` equal to the stage artifact's recorded SHA-256, `routes`, `triage_ref`}, the coordinator's triage of every finding (accepted / rejected-with-evidence / sample-context) is recorded with the stage record, and a re-render invalidates both the cold pass and the approval. No named external web route is mandatory; any independent reviewer route actually run counts, recorded by name in `routes`. The `triage_ref` must resolve to the real structured triage file, and entries sealed by the current tooling also store its SHA-256 as `triage_sha256` (audit 2026-11-22, item H). From Episode 18 this is derived inside the six-category release decision (final viewing), not a separate seal gate (flip, 2026-12-10); earlier entries keep the machine force of their date. [machine] Source: docs/DECISIONS.md, 2026-11-22 (cold-review gate) and 2026-12-10 (THE FLIP); docs/RULES.md [A15]; the cold-review skill.
- F8 — The episode's stills pack (contact sheets of every shot's probe stills, tools/build_stills_pack.py) is assembled and measured by the deterministic stills/preflight machinery before the full render, and its independent review — recorded as `stills_review` {`pack_ref`, `pack_sha256` equal to the assembled pack's SHA-256, `routes`, `triage_ref`, `muted_probe`}, with the muted-viewer probe's expected readings from the shot list and every mismatch triaged in the record — is advisory from Episode 18: it runs and reports, it does not block the render (flip, 2026-12-10; viewer protection is carried by the deciding framing and final-viewing categories). No named external web route is mandatory. A changed shot list or still invalidates the pack. Entries dated before Episode 18 keep the blocking form of their date. [machine] Source: docs/DECISIONS.md, 2026-11-23 (early-detection layer) and 2026-12-10 (THE FLIP); the cold-review skill.
- F9 — The determinism spot-check must PASS at the join: the render record bound as the stage artifact carries a `determinism_check` / `spot-check` gate outcome of PASS with `probes_compared` ≥ 1 — the normalised comparison (temporal search window + structural match, values in the deliverable spec's `determinism` group) ran against the preflight key stills, which the checker resolves relocatably and verifies against the record's bound hashes. A FAIL, a BLOCKED or a missing outcome blocks the stage record like any other gate failure for pre-flip entries; from Episode 18 the spot-check is advisory (flip, 2026-12-10) — it runs and reports inside film integrity, it does not block. Applies to stage entries dated on or after 2026-12-06. [machine] Source: whole-system synthesis §2g and docs/DECISIONS.md, 2026-12-05 (programme item (g), lib-2.17).

## Publication (state stage: final_package)

- P1 — Upload as private, then schedule in the next free cadence slot: long videos Tuesday, Thursday or Saturday 16:00 America/New_York, one Short every day 16:20 America/New_York; never upload directly as public, and there is no one-video-per-day cap. [attestation] Source: docs/RULES.md [C16]; docs/RUNBOOK.md (YouTube upload). WS5 (2026-12-10): machine-enforced; the attestation line is deleted from episode 18 (refused if present), earlier entries keep it.
- P2 — Verify with `channels.list` that the upload token sees Time And Ledger before any upload; never upload with a token bound to another channel. [attestation] Source: docs/RUNBOOK.md (OAuth picker rule); docs/LESSONS.md, L352. WS5 (2026-12-10): machine-enforced; the attestation line is deleted from episode 18 (refused if present), earlier entries keep it.
- P3 — Deliver captions as a separate `captions.srt`, never burned in, and verify the inserted captions track by read-back before claiming it exists. [attestation] Source: docs/RULES.md [S50]; docs/DECISIONS.md, 2026-11-10 (SRT in the publication package); docs/LESSONS.md, L351. WS5 (2026-12-10): machine-enforced; the attestation line is deleted from episode 18 (refused if present), earlier entries keep it.
- P4 — Ship exactly three distinct, truthful title and thumbnail pairings with one recommendation; each thumbnail is a genuine decodable JPG or PNG, 16:9, at least 1280×720 and at most 2,000,000 bytes, never artificially enlarged. [attestation] Source: docs/RULES.md [K24]; TOOLCHAIN/RULES/thumbnail-policy.md.
- P5 — Run the Gemini machine QC as the pre-publication check inside its code-enforced request budget; on HTTP 429 stop with the partial report. [attestation] Source: docs/DECISIONS.md, 2026-11-20 (Gemini machine QC); docs/RUNBOOK.md (Gemini machine QC).
- P6 — Publish verified handoffs as versioned GitHub releases under K09 (repo public only while the Actions quota requires it, private again when it resets; the K09 never-list never enters a public release); never replace an existing release. [attestation] Source: docs/RULES.md [K09]; docs/DECISIONS.md, 2026-12-10 (visibility ruling).
- P7 — Set the video language and the title/description language to English in the upload metadata. [attestation] Source: TOOLCHAIN/SYSTEM/scripts/python/youtube_upload.py (built-in defaults, 2026-11-20). WS5 (2026-12-10): machine-enforced; the attestation line is deleted from episode 18 (refused if present), earlier entries keep it.

## Exceptions register

A waiver of any rule above exists only as a row in this register. A
waiver mentioned in a stage record or a run report without a row here
is not a waiver. No owner, no waiver; no expiry, no waiver. Default
lifetime 90 days from the owner's approval. On expiry the rule bites
again until the owner renews the waiver — renewal is a NEW row with a
new reason, never an edited expiry — or the underlying item is fixed.
At most one renewal row per (rule, path): a third row requires fixing
the underlying item instead.

The machine-readable source the episode-state gate reads is
`docs/exceptions-register.json`; the table below renders the same rows
for human readers, and the two must not drift (the episode-state tests
fail if they do). Seeded 2026-11-22 with the standing waivers, by the
owner's delegated approval of the same date (docs/DECISIONS.md).

| ID | Rule | Path | Reason | Owner | Expires |
|----|------|------|--------|-------|---------|
| W1 | X2 | docs/ledger/task/e1-1929/episode-state.json (text_lock stage only) | E1 review waiver 1 of 2: the pool "underwater by Tuesday" line (B9S3) is a spoken inference; basis declared in claim C09's limitations (arithmetic on C09+C10: pool bought above Thursday's market; Dow fell about 23% Mon-Tue); the reworded sentence carries its own quantification. Lapses earlier if E1's final seal lands first. | Nikita | 2027-02-20 |
| W2 | X2 | docs/ledger/task/e1-1929/episode-state.json (text_lock stage only) | E1 review waiver 2 of 2: "Babson was right" / "mocked him" (B3) are narration-voice verdicts on the documented C06 prediction and the documented dip-and-recovery; no new fact, quantity or cause asserted. Lapses earlier if E1's final seal lands first. | Nikita | 2027-02-20 |
| W3 | X2 | docs/ledger/task/e6-wildcat/episode-state.json (text_lock stage only) | E6 Oakland County figure ($5,000 x 3) is single-source: waived with basis recorded in claim C20 — Felch presents the example as drawn from the commissioners' report, and Pritchette's report (S3) independently documents the same machinery at the Oakland banks; the round-1 reviewer concurred with the waiver. | Nikita | 2027-02-20 |
| W4 | D15 | docs/ledger/task/e11-morgan-belmont/episode-state.json (scene_sample stage only) | E11 (the Morgan-Belmont gold syndicate) scene_sample: text-page flat backing measures 66.036% of runtime against the 40% cap. The episode's primary evidence is documents — the syndicate contract, the syndicate's own account book, U.S. Treasury annual reports — and every backing is bound to its spoken line by the validator's evidence check. Council (shora) decision 2026-11-29, 4 voices to 1 for the waiver (Xingchi Sol, Gemini Neon, Duck Opus 5.5, ML.ai Opus 5.5R for; ML.ai GPT 6.1R Sol against, after a classifier audit the coordinator ran: the frozen classifier re-derives 66.036% and buckets by register exactly as D15 defines), under the owner's standing delegated approval of 2026-11-23; full record in docs/ledger/task/e11-morgan-belmont/shora-d15-decision.md. Cold-review evidence: stills rounds found 7 defects, all fixed, no slideshow finding; two video cold-review routes on the samples returned zero accepted defects. Longest consecutive flat run measured at 96.5 s (E11_50-E11_59, the Ledger accounting sequence; templates and pages alternate inside it). Episode-scoped only; a future waiver needs the same independent-viewer evidence. | Nikita | 2027-02-27 |
| W5 | RELOCATION | docs/ledger/task/e12-jekyll-island/episode-state.json (voice stage only) | E12 (Jekyll Island 1910) voice stage: the entry was sealed on 2026-11-30 with its tts_journal and narration_alignment bindings written as absolute paths from the sealing machine (worktree kit-wt-e12), so the bindings resolve on no other machine — a checker defect (an absolute path discarded the record directory in resolution), fixed at the root in v2.12 item 6. The sealed record is never rewritten. This row lets the checker relocate exactly those two bindings, and no others: each is resolved inside the packet by its recorded SHA-256 (tts_journal 7d9d2e1c7ffc9a97594fb7a57adccb933de687fb2a58bd6ec01574a728a951c2, replacement path tts-journal.jsonl; narration_alignment 21d80189b8ff6a4caa5d9b758e2628d9acf9e3ae13164724a5d27c5d45b61930, replacement path narration-alignment.json) and then passes every normal check; a missing or altered file stays blocked. Council (shora) decision 2026-12-02, v2.12 item 6 Decision 1 (Xingchi, Duck, Gemini, Hark, Notion), under the owner's standing delegated approval of 2026-11-23. The coded path covers only entries first sealed before the root fix (2026-12-03); this exception is permanent for this sealed record because the seal itself is immutable — it does not lapse for this record, and it authorizes no other record, stage or binding. | Nikita | 2999-01-01 |
| W6 | P5 | docs/ledger/task/e12-jekyll-island/episode-state.json (final_package stage only) | E12 (Jekyll Island 1910) final_package: the Gemini machine QC video pass required by P5 could not be completed — four attempts across 2026-12-01 to 2026-12-03 all failed on the provider's side (two HTTP 503, one dropped connection mid-run, one connection closed without a response), each returning verdict INCOMPLETE with zero findings; 4 of the episode's 5-request budget consumed, and the remaining request is not spent on a fifth attempt. The film passed every other pre-publication check: the full machine gate suite on the render (its FAILs adjudicated in the packet's Gate 5 record), the stills and samples cold reviews with all accepted defects fixed, and the owner viewed and approved the film himself on 2026-12-01. Recorded under the owner's standing delegated approval of 2026-11-23. Episode-scoped only. | Nikita | 2027-03-03 |
| W8 | P5 | docs/ledger/task/e13-eo-6102/episode-state.json (final_package stage only) | E13 (Executive Order 6102, 1933) final_package: the Gemini machine QC video pass required by P5 could not be completed — two attempts on 2026-12-03 (high media resolution, then the RUNBOOK's recorded default-resolution fallback) both failed on the provider's side with HTTP 503, each returning verdict INCOMPLETE with zero findings and zero requests served. The other passes completed clean on the final film the same day: text (52 factual claims checked against the provided sources, fully supported, no defects) and stills (the four fixed shots' frames, no defects); the audio pass completed at Gate 3 on the sealed narration master. Episode QC spend: 3 of the 5-request budget; the remaining requests are not spent on further video-pass attempts. The film passed every other pre-publication check: the full machine gate suite on the render (its FAILs adjudicated in the packet's Gate 5 ruling, extended to this film in build/gate5/coordinator-ruling-fix1.md), the cold review of the film with all accepted defects fixed in the fix round and frame-verified by the coordinator, and the owner viewed and approved the film himself on 2026-12-03. Recorded under the owner's standing delegated approval of 2026-11-23. Episode-scoped only. Numbering: W6 is E12's P5 waiver and W7 the programme-level D6 waiver (both recorded on main); this row takes W8 so no ID collides across branches. | Nikita | 2027-03-03 |
