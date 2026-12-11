# Production line — one line, ticked stage by stage (owner order 2026-12-10)

One explicit step-by-step line. **No stage advances until its
checklist is ticked complete.** From Episode 19 this is
machine-enforced, not prose: every stage entry in
`episode-state.json` carries `line_checklist`, and the seal
refuses a missing, extra, unticked or unevidenced item
(`_line_checklist_errors` in
`TOOLCHAIN/SYSTEM/scripts/python/episode_state.py`). Because
record, verify and the previous-stage gate all run the same
check set, an unticked stage also blocks recording the next
stage. E18 and earlier are exempt and never re-judged.

Why: ticking used to be attestation presence (declared, not
evidenced) plus prose checklists no seal read. Every episode
found a new defect downstream — E18's wrong 1779 figure was
caught only after narration, scenes and a full render. The
line puts each check at its own station, with evidence,
before the next station starts.

## How a tick works

Each item is exactly one of:

- `{"status": "done", "evidence": {"artifact": "<packet-relative path>", "sha256": "<hex>"}}`
  — the evidence file is preserved in the episode packet, its
  bytes hash to the bound value, AND it validates as that
  item's typed producer artifact (Batch C item 9): schema +
  identity + binding to what it checked. One generic file
  ticks nothing; the same artifact file or the same sha256
  bound to two distinct items refuses the seal, packet-wide
  across all stages (e.g. one triage file cannot tick both
  `factual_pass` and `cold_review`). No producer
  is two items' evidence and there are no shared-evidence
  exceptions today; a future sharing must be declared
  in `LINE_SHARED_EVIDENCE` in code, named by `stage:item`
  keys with its reason.
  Derived items bind the specialised validator's own record:
  `demand_evidence` a T6 Gate-1 artifact
  (`timeledger.gate1-autocomplete/trends/outlier.v1`) bound
  in the topic entry's `demand_evidence`;
  `competitor_transcripts_comments` a transcript/comments
  artifact bound in the M1 `comparison_evidence`;
  `claims_verified` the X8 `timeledger.claim-verification.v1`
  artifact bound in the text_lock entry (which itself binds
  the claim ledger and accounts for every narration figure);
  `sample_built` the D12
  `timeledger.samples-completion-manifest.v1`;
  `factual_pass` / `cold_review` the D16 / F7 triage file
  whose hash the entry's review record binds. Every other
  item is a human judgement or record and carries a typed
  receipt `timeledger.line-<item>.v1` (episode, date on or
  before the stage entry, `recorded_by`, the item's fields,
  and the hashes it is bound to — script, audio or exact
  film sha256 as applicable; owner viewing binds the exact
  film sha256 and names the owner). The schema per item is
  `LINE_EVIDENCE_SCHEMAS` in
  `TOOLCHAIN/SYSTEM/scripts/python/episode_state.py`; this
  file and the code are pinned together by test.
- `{"status": "waived", "register": "<row id>"}` — standing
  only on an applicable exceptions-register row whose rule is
  `LINE:<stage>:<item>` (owner + expiry mandatory, as every
  waiver). There is no bare `na`.

Record with `scripts/episode_state.py record ... --line-checklist FILE`
(JSON holding the stage's ticked items).

## The line

Stations in order; the state stage that seals each station in
parentheses. Detail rules stay in `docs/STAGE_RULES.md`; this
file is the one ordered line and names the evidence each tick
must bind. (It absorbed the former per-video checklist,
2026-12-10: before text lock, the station 1–3 items are
presented as one checklist — every item either done with its
evidence named, or explicitly not done with the reason; a
silent gap fails the checklist and text does not lock over an
unexplained item. Missing or negative demand evidence is
stated, not dressed up.)

### 1. Topic + demand (`topic`)
- [ ] `demand_evidence` — exact target query + dated, typed,
      hash-bound autocomplete / Trends / outlier artifacts
      (rule T6; evidence: the demand-evidence record file).
      Routes: `scripts/gate1_autocomplete.py`,
      `scripts/gate1_trends.py`, `scripts/gate1_outlier.py`
      (small-channel videos far above their subscriber base)
      and the per-candidate `scripts/gate1_topic_check.py`;
      routes and limits in docs/CAPABILITIES.md.
- [ ] `catalogue_updated` — series catalogue updated: topic
      committed, queue head is the next episode (evidence:
      catalogue snapshot or the marking record).

### 2. Competitor audit (`comparison`)
- [ ] `competitor_transcripts_comments` — top competitor
      videos for the exact query (no three-video cap); every
      selected competitor's transcript (or recorded
      no-captions; `scripts/transcript_fetch.py` into the
      packet, typed SHA-256 manifest) + top comments read
      (`scripts/comment_mining.py` per competitor, 1 quota
      unit per video), audience wants/requests/corrections
      noted; a competitor set with no comment evidence is
      recorded as such. Per-competitor floor (M1; evidence:
      comparison_evidence record).
- [ ] `content_gap` — gap table: covered / missed / our
      primary-source angle (evidence: gap table file).
- [ ] `angle_hook` — angle in one line + opening hook
      (evidence: angle record).
- [ ] `titles_3` — 3 query-first titles (evidence: titles file).
- [ ] `thumbnails_3` — 3 thumbnails made by the agent in
      Google Flow (Nano Banana 2.1, 16:9, x4; every prompt
      contains "YouTube Thumbnail"; 3 prompts = 12 images;
      best image per thumbnail picked; text typeset by the
      agent at exactly 1280×720), or the 3 prompts/angles
      recorded where images follow text lock and the images
      checked against this list when made. Three concepts are
      always prepared; Test & Compare only at ≥3,000 expected
      impressions, else the single best query-first
      title+thumbnail pair ships (evidence:
      thumbnails/prompts record).

### 3. Research verified → text lock (`text_lock`)
- [ ] `claims_verified` — every claim and number in the text
      verified against its primary source BEFORE the lock;
      unresolved claims are zero or explicitly removed
      (evidence: claim-verification artifact binding the
      claim ledger, one preserved source snapshot + quoted
      pinpoint per source, spelled-out figures and bare
      years and comparisons accounted — STAGE_RULES X8).
      This station exists so a wrong figure dies here, not
      after render.
- [ ] `story_review` — independent story-craft review sheet,
      every FAIL fixed/re-reviewed or waived (X1/X2;
      evidence: review sheet).
- [ ] `quotes_verified` — every verbatim quotation an exact
      substring of its cited source; quotes_plan declared
      (X5/X7; evidence: quotes plan / verification record).

### 4. Narration (`voice`)
- [ ] `single_take` — one whole take, Charon, style exactly
      "Investigative, conversational" (V1–V3; evidence:
      voice record / TTS journal).
- [ ] `alignment_checked` — alignment verified, impossible
      ASR words excluded and counted (V7; evidence:
      alignment record).
- [ ] `listening_check` — internal listening check recorded
      (V5; evidence: listening-check record).

### 5. Images + scenes + sample (`scene_sample`)
- [ ] `images_licences` — Arkivism (arkivism.com) searched
      as the discovery front-end before archive-by-archive
      hunting (`arkivism_searched: Y/N` in the pool record, N
      only with the reason); Arkivism's public-domain label
      is a pre-filter, never proof — every image's licence
      binds from the ORIGINAL source page only, never from
      Arkivism's label (D4; evidence: pool record).
- [ ] `scenes_built` — full scene set built: counting number
      cards, eye-aimed zooms, readable labels, music bed
      covering the whole film (evidence: shot list /
      preflight record).
- [ ] `sample_built` — one-path full-mix samples + stills
      measured by the deterministic machinery (D12;
      evidence: completion manifest).
- [ ] `factual_pass` — fresh-eyes factual pass over the
      samples: every on-screen date, figure, name, EndCard
      promise (D16; evidence: factual-review triage).

### 6. Render + final checks + cold review (`full_render`)
- [ ] `render_complete` — full render via GitHub Actions,
      deterministic encode (evidence: render record).
- [ ] `final_checks` — final gates on the exact film bytes:
      film integrity, word-sync, framing (evidence: gates
      record).
- [ ] `cold_review` — independent cold pass over the exact
      film, run by the agent itself (one 480p ~17 MB copy
      for all reviewers; the owner is never handed a link or
      prompt to run), every finding triaged (F7; evidence:
      cold-review triage).

### 7. Owner viewing → publish → seeding/Shorts (`final_package`)
- [ ] `owner_viewing_approval` — private film delivered with
      the defects list in the same message; owner approval
      bound to the film hash (evidence: approval record).
- [ ] `publish_scheduled` — private upload, scheduled
      Tue/Thu/Sat 16:00 ET, captions verified by read-back,
      single query-first title unless Test & Compare clears
      3,000 expected impressions (evidence: upload record).
- [ ] `studio_order` — base custom thumbnail FIRST, then
      Test & compare (only at ≥3,000 expected impressions),
      location United States, recording date on publication
      day only (Studio rejects a future recording date),
      guide comment posted and pinned, verified by reopening
      the edit page; all Studio work is the agent's, the
      owner is never asked to click these (evidence: Studio
      read-back).
- [ ] `seeding_shorts_plan` — Quora/Reddit seeding scheduled
      (browse-wait-post) + Shorts planned from this episode
      (standalone moment, hook in the first 2 seconds, span
      on a caption-cue boundary) in the daily 16:20 ET
      rotation (evidence: seeding/Shorts schedule record).

Evidence/design packs for external agents are not a line
item (conditional work, no per-episode producer): the rule
stands as STAGE_RULES P6 — every pack is committed into the
repo (`docs/audit/<pack-name>/`), the prompt names the repo
path and commit and tells the agents to fetch the files
themselves, and pack files/zips are never sent to the owner
as chat attachments.
