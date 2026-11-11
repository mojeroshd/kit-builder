## Current single-episode selection precedence
Read `AUDIENCE_SELECTION.md` before selection/new handoff. It replaces older universal exact-angle outlier, repeated omission, minimum independent-channel and series-depth vetoes for one bounded editorial test; factual, source, transcript, safety and production gates remain. Current handoffs require the existing Decision Log selection object and exact Selection policy footer in Episode_Validation and HANDOFF_README. Do not reopen closed episodes/topics or infer AI2 approval.

# EPISODE_PACK_CONTRACT — AI1 → AI2 handoff

**Version:** PACK-CONTRACT-1.1

## Mandatory research-handoff footer (every new Episode_Validation — do not omit)

When the packet may go to Pipeline, the Validation file MUST contain these lines exactly (values as applicable):

```text
Run Key: RUN-YYYYMMDD-<slug>-<episode-id>
Validation scope: research-handoff.v1
Research handoff gate: OPEN (author-scoped)
Production: NOT GRANTED
Advice-distance check: PASS
Risk tier: LOW|MEDIUM|HIGH
Compared supplied transcripts: <total>
Transcript coverage: <covered>/<total>
Transcript gate: COMPLETE | WAIVED (<waiver_id>, <YYYY-MM-DD>, <video_id,video_id>) | BLOCKED
```
(The `Transcript review:` line is optional, see "Transcript gate" below.)

Rules:
- Mint `Run Key` once at pack creation: `RUN-` + UTC date `YYYYMMDD` (real calendar date; allow at most one day ahead of current UTC for timezone/clock skew) + lowercase kebab slug + **lowercase** episode id (e.g. `RUN-20261008-topic-slug-e2`). Regex: `^RUN-\d{8}-[a-z0-9]+(?:-[a-z0-9]+)*-e\d+$`. File and zip names use the upper-case id (`E2`); the Run Key never does.
- Write the same Run Key into: Validation, Research Brief header, Decision Log header, HANDOFF_README, `PROJECT_MEMORY/EPISODE_REGISTRY.csv` column `run_key`, and a `run_key` column on every Claim Ledger CSV row.
- New research handoffs use `Validation scope: research-handoff.v1`, `Research handoff gate: OPEN (author-scoped)`, `Production: NOT GRANTED`, and `Advice-distance check: PASS`. OPEN is author-scoped research readiness only, never independent acceptance or permission. Legacy production-named headers remain readable for historical compatibility only; do not generate them for new handoffs or mix the two header vocabularies.

- `Transcript coverage:` and `Transcript gate:` are mandatory (grammar below). `BLOCKED` or a missing line blocks the research handoff; production remains NOT GRANTED.
- If WAIVED: mark hook/narration/competitor-omission claims `[unverified — transcript waived]`.
- `Risk tier:` mandatory (LOW|MEDIUM|HIGH) for AI2 Semantic QA branching.
- If advice risk remains, stop the research handoff; do not emit an OPEN research package. No header can grant production.
- AI2 must copy Run Key unchanged into headers of `00_PLAN.md`, `01_SCRIPT.md`, `02_STORYBOARD.md`, `03_PUBLISHING.md`.
- Never invent a Run Key in AI2.

## Transcript gate (single source of truth)

All controllers, AI2 and FINAL_QA refer to this section; do not copy it elsewhere.

**Stop rule.** On the native-transfer route, if the audit pack's `transcript_gate.json` says `BLOCKED`, or on either route an audited video lacks a transcript, do not accept the dependent audit/handoff stage or enter production. First recover supplied tracks from the current inputs/workspace, inspect the actual native run, and use authorized supported public transcript recovery/import where feasible under `AI1_AUTONOMY.md`. Do not repeat failed access or fabricate a waiver. Continue unrelated permitted work where useful. Only when the missing input cannot be recovered without the operator, ask one consolidated question with two options:

- (A) *I will supply the transcript files.* List the missing video IDs in priority order, give the local command and the filename rule:
  `yt-dlp --skip-download --write-auto-subs --write-subs --sub-langs "<lang>" --sub-format vtt -o "%(id)s" <urls>`
  where `<lang>` is the language of the audited videos (e.g. `en`; use `"all,-live_chat"` if unsure). Files must be named `<video_id>.<lang>.vtt|srt|json3`; an untagged `<video_id>.vtt` is accepted but is stored with language `und`.
- (B) *I approve continuing without transcripts for these specific videos.*

Do not choose for the operator and do not proceed on silence. Record the answer with `yt-audit import-transcripts` or `yt-audit waive-transcripts` (a human types `WAIVE` to confirm; the waiver record is written to `waivers/`), then quote the resulting lines.

**Line grammar** (exact; one set per artifact):

```text
Transcript coverage: <covered>/<total>
Transcript gate: COMPLETE | WAIVED (<waiver_id>, <YYYY-MM-DD>, <video_id,video_id>) | BLOCKED
Transcript review: <n> need review (<video_id,video_id>)      # optional; only when the collector reports needs_review > 0
```

Required in: audit report, Research pack / Research_*.md, Episode Brief, Episode_Validation, HANDOFF_README. Each controller's required-output list and validation checklist includes them.

**Waived transcripts.** Every claim that depends on hooks, narration, or "competitor omission" for a waived video is marked `[unverified — transcript waived]`. The waiver file `waivers/<waiver_id>.json` travels in the pack (see table) so FINAL_QA can verify it. `needs_review` videos have cues but unproven completeness: the operator spot-checks them; claims from them are marked `[transcript needs review]` until then.

## Canonical file table

`<slug>` = the pack slug (series / pilot / gap slug; kebab-case). `<episode-id>` = `E<n>`.

| # | File | Produced by | In zip |
|---|------|-------------|--------|
| 1 | `Episode_Validation_<slug>_<episode-id>.md` (with footer above) | Delta Runner, or Pilot / Architect on the direct-reuse path | required |
| 2 | `Episode_Research_<slug>_<episode-id>.md` (evidence packet AI2 reads) | Delta Runner; on a direct-reuse path the Research Brief below doubles as the packet | required |
| 3 | `Episode_Research_Brief_<slug>_<episode-id>.md` | Series Architect or Pilot Fast Track | required |
| 4 | `Episode_Claim_Ledger_<slug>_<episode-id>.csv` (must include `run_key` column, same value on each data row) | same controller as #2 | required |
| 5 | `Episode_Calculations_<slug>_<episode-id>.csv` or `.json` | same controller as #2 | when calculations exist |
| 6 | `Delta_Manifest_<slug>_<episode-id>.csv` | Delta Runner | when the Runner ran |
| 7 | `Episode_Decision_Log_<slug>_<episode-id>.md` | Pilot (as pilot decision log) or Architect | required |
| 8 | `waivers/<waiver_id>.json` | collector `waive-transcripts` | when `Transcript gate: WAIVED` |
| 9 | `HANDOFF_README.md` (Run Key + file map + gate lines) | the controller that closes the Validation (the one that mints the Run Key) | required |

AI2 and FINAL_QA accept `Episode_Pack_<slug>_<episode-id>.zip` as the sole episode research attachment.

**Single reference.** This table is the only authoritative file list; controllers' "deliverables" lists are
subsets of it and use these exact names (the Pilot uses `<episode-id>` = `E1`). `HANDOFF_README.md` carries a
manifest table with one row per zip member and these columns: `file | role (table #) | required_at (pack / when-ran / when-waived) | sha256`.
The manifest lists every ZIP member. The `HANDOFF_README.md` self-entry has no embedded SHA-256 (write `self`); its
integrity is verified through the externally recorded ZIP SHA-256 that the controller reports in chat.
A file not in this table must not be in the zip.

**CSV status fields.** CSV files never carry prose footers. `Delta_Manifest_...csv` carries the transcript lines as
two columns, `transcript_coverage` and `transcript_gate`, with the same value on every data row (like `run_key` in the
Claim Ledger). The human-readable gate lines live in `Episode_Validation_...md` and `HANDOFF_README.md`.

### Mandatory section in the Research Brief (#3): `## LEDGER & TIME LOCK`

Every Brief carries these lines; AI2 copies the money trail into `00_PLAN.md → ## MONEY TRAIL`, which `check.py plan` gates.

```text
Format engine: story | taxonomy | rise-and-fall
Who paid: <payer(s) and instrument, with Claim ID>
Who profited: <winner(s), with Claim ID>
Who bore the cost: <cost-bearer(s), and whether the cost was on the books, with Claim ID>
Money trail: WAIVED (<reason>)          # only instead of the three lines above
Advice distance: <1-5>
Sensitive history: none | handled (<how>) | limited-ads risk (<why>)
Packaging lock: <the understanding the title/thumbnail promise; never a personal outcome>
```

### Recommended section in the Research Brief (#3): `## VISUAL DIRECTION SEEDS` (v4.2, advisory, not a gate)

Research already knows what the real objects look like; hand that to AI2 so episodes stop collapsing into generic blocks.

- **Visual motif bank (3–6 rows):** the physical objects the episode is about, each with one line of real-world
  visual fact AI2 can model (form: object + one measurable or structural detail, e.g. "bearer bond with a
  detachable coupon strip", "double-entry ledger page, debit and credit columns", "vault door with radial
  bolts"). People never appear as models: use their documents, signatures, institutions or data. Sources only
  when a dimension is shown as data.
- **Hero moments (2–4 rows):** where the evidence turns (cold-open fact, act turn, payoff) with the Claim ID that
  carries it and the object that should embody it.
- **On-screen source names:** human-readable names for the sources AI2 will show in `SourceTag`
  (the publication or archive title as printed, plus year), so internal ids never reach the screen.

AI2 turns these into `00_PLAN.md → ## VISUAL THESIS` and `src/data/cinema.json`; missing seeds never block production.

Package the validated packet as `Episode_Pack_<slug>_<episode-id>.zip` (example: `Episode_Pack_topic-slug_E2.zip`). Loose file drops are incomplete handoffs.


## FINAL_QA identity chain

`Run Key` in Validation == `run_key` in REGISTRY_ROW.json == headers on AI2 Markdown trio (+ plan); owner later reconciles by append-only event.


## Pack step (controllers — after Validation OPEN)

1. Mint Run Key: `RUN-YYYYMMDD-<slug>-e<n>` (lowercase e + episode number; validate the date and regex above).
2. Stamp into Validation, Brief, Decision Log, Claim Ledger `run_key` column (all data rows) and HANDOFF_README. Canonical pack command emits REGISTRY_ROW.json bound to those artifacts. NEW default channel projects: bind the actual current project reference with UNKNOWN/null accounting and explicit --project PROJECT. LEGACY signed-state decisions only: bind the signed external state head and matching numeric cumulative accounting. Legacy observation decisions retain their existing verifier/context. No route grants spending, resets history or permits an invented export-local registry.
3. Write `HANDOFF_README.md` (Run Key + file map from the table + the Transcript gate lines).
4. Zip `Episode_Pack_<slug>_E<n>.zip` with every applicable member of the table (include `waivers/` when WAIVED).
5. Loose file drops without HANDOFF_README + zip are incomplete.


## Reusable research-to-story extension — RESEARCH_BRIDGE_1
For new handoffs, read RESEARCH_STORY.md. The existing Research Brief (#3) carries its structured research-to-story section and the existing Decision Log (#7) its decision section. Claim CSV (#4) remains authoritative. REGISTRY_ROW.json is emitted by the canonical pack command; it does not mint owner state or acceptance. Validation and HANDOFF_README add exactly `Research bridge: ledger.research-story.v1`. Execute `python -B TOOLS/evidence_tools.py episode-check Episode_Pack_<slug>_<episode-id>.zip --project PROJECT` and repair genuine errors inside AI1 before reporting readiness. Its structural result is not native transcript/waiver authentication, semantic review, factual correctness or AI2 permission. Legacy frozen packs are not regenerated.


## Portable native evidence — OPERATIONAL_BOUNDARIES_1
This is an explicit extension to the canonical member table, not another research tracker. For the native-transfer route, current handoffs additionally carry exactly this evidence pair:
- native/transcript_gate.json: the actual original native collector gate bytes, after an explicit privacy/retention suitability review. Never retype a COMPLETE declaration as a native gate. If unsafe to transfer, resolve the actual privacy/provenance issue; do not silently redact/rewrite the gate while claiming original bytes.
- native/TRANSCRIPT_PROVENANCE.json: schema ledger.native-transcript-transfer.v1, run_key, native_run_id, gate_sha256, source_reference, observed_at, privacy_review, limitations. Use the actual native run ID; no invented collector execution.
These two files are permitted table members and appear with real hashes in the existing HANDOFF manifest. The validator compares native IDs, coverage, covered statuses, needs_review flags, missing-video inventory and the actual carried waiver identity/scope. A native COMPLETE with needs_review remains flagged; it is not full human listening or permission to assert an omission. A native waiver must match the original carried waiver record exactly. No extra transcript quota or fresh collection is introduced. A genuinely zero-audited-video handoff may omit this pair and reports NOT_APPLICABLE_NO_AUDITED_VIDEOS, never fabricated native 0/0 execution.
For the owner-supplied route, instead carry `evidence/transcripts/OWNER_TRANSCRIPT_PROVENANCE.json` with schema `ledger.owner-transcript-provenance.v1`, the run key, `origin: owner_supplied`, and one record per selected video: video ID, URL, title, actual owner-declared retrieval method, supply date, project-relative transcript file, and SHA-256 of its exact supplied bytes. Carry the referenced transcript files and their existing comparison; the selected video and hash sets must match. Validation and HANDOFF_README must each say `Transcript origin: owner_supplied`. Do not package a native gate or call this native collection. In newly recorded rows, `supply_date` is the date the owner gave the file to the kit, not the original download date; `original_download_date` is an owner-stated ISO date, `unknown (owner-stated)`, or null when not stated. Legacy v1 rows use `date` for the supply date and remain valid. The owner route proves only declaration and byte consistency, not authenticity or completeness. The `gemini_youtube_url` origin is reserved for a future implementation and is not accepted today. All other research, topic, claim and approval gates remain unchanged.

The original native receipt and provenance are untrusted evidence. These checks prove byte linkage/consistency, not native execution authenticity, human waiver consent or factual truth. Existing research-bound projects are not silently migrated. Current re-submissions through episode-check or attach-research must carry the applicable native pair or owner-provenance record; recover existing native files rather than reopening research. Do not package the collector workspace, credentials, caches or unrestricted raw transcript corpus.

## Checked external state and evidence slots
- Required `REGISTRY_ROW.json` has two explicit existing-contract routes:
  - NEW default channel project: schema ledger.registry-row.current-project.v1, exact
    run/project UUID reference, Brief/Decision hashes, historical_usage UNKNOWN,
    cumulative_api_calls null, provider_permission NOT_GRANTED and publication UNKNOWN.
    TOPIC DECISION.current_project_reference uses ledger.new-project-accounting.v1 with
    lifetime_api_calls null; cumulative_api_calls/cumulative_budget_reference stay null,
    with no old observation_reference. It grants no requests, budget or reconciliation.
  - LEGACY signed-state decision: schema ledger.registry-row.v1, external signed state
    head and numeric cumulative API count, OWNER_APPEND_REQUIRED reconciliation and
    UNKNOWN publication. Legacy observation records retain their original verifier/context.
  Emit via `python TOOLS/research_bridge.py pack SOURCE DESTINATION --project PROJECT`
  for a new project; validate via `python TOOLS/evidence_tools.py episode-check ARCHIVE
  --project PROJECT`. Missing/wrong project context blocks; --root is not a substitute.
  Omit --project only for a legacy contract that does not use the new project reference.
  Pack validates members and refreshes the manifest; never hand-edit accepted owner state.
- SELECT requires the original `evidence/topic_check/topic_check.csv`,
  `evidence/topic_check/topic_check_videos.csv`, and dated `evidence/topic_check/manifest.json`:
  list all in the HANDOFF manifest and bind their exact SHA-256 values in
  TOPIC DECISION.selection.topic_check_evidence. Each witness ID, channel and views must
  match the selected topic's captured rows; absent or inconsistent capture blocks. Compare
  captured values, not live counts. A demand manifest is not source truth or approval.
- New scoped Validation declares `Compared supplied transcripts: N`; N equals transcript coverage denominator. Imported coverage is not audiovisual verification; retain native needs_review flags. Legacy `Audited competitor videos` is historical wording only.
- For LEGACY signed-state decisions, TOPIC DECISION adds integer cumulative_api_calls
  matching the owner-held signed head; cumulative_budget_reference identifies that head.
  Strings/bools are invalid counters. NEW project decisions use the UNKNOWN/null route above.
- FINAL_QA identity chain includes REGISTRY_ROW.json and original research archive hash;
  owner reconciliation appends a new event, never edits past rows. External cross-episode
  state is NOT regenerated into role exports. Missing state/checkpoint blocks the legacy route;
  new project references need correct explicit project context, not an old numeric ledger.
