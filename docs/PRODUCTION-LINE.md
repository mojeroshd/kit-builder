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
stage. **Publication enforces the line too** (Batch 3,
2026-12-11): `set-visibility` from Episode 19 refuses unless
every stage passes `episode_state check` under current rules —
there is no hash-only identity route for E19+. E18 keeps its
flip-era route and is never retro-blocked; E18 and earlier are
exempt from the line and never re-judged.

Why: ticking used to be attestation presence (declared, not
evidenced) plus prose checklists no seal read. Every episode
found a new defect downstream — E18's wrong 1779 figure was
caught only after narration, scenes and a full render. The
line puts each check at its own station, with evidence,
before the next station starts.

## How a tick works

Each enforced item binds its **producer or read-back artifact
directly** (Batch 3, 2026-12-11). There is no agent-authored
receipt: the former `timeledger.line-<item>.v1` schemas are
deleted, and a JSON file claiming a judgement was made ticks
nothing. The evidence is the tool's own output, the work
product file itself, or the platform's read-back:

- `{"status": "done", "evidence": {"artifact": "<packet-relative path>", "sha256": "<hex>"}}`
  — the evidence file is preserved in the episode packet, its
  bytes hash to the bound value, AND it validates as that
  item's producer artifact (schema + identity + binding to
  what it checked; `LINE_EVIDENCE_SCHEMAS` in
  `episode_state.py`). `thumbnails_3` binds a list of three
  such bindings, one per thumbnail image file. One generic
  file ticks nothing; the same artifact file or the same
  sha256 bound to two distinct items refuses the seal,
  packet-wide across all stages. No producer is two items'
  evidence and there are no shared-evidence exceptions today;
  a future sharing must be declared in `LINE_SHARED_EVIDENCE`
  in code, named by `stage:item` keys with its reason.
- `{"status": "waived", "register": "<row id>"}` — standing
  only on an applicable exceptions-register row whose rule is
  `LINE:<stage>:<item>` (owner + expiry mandatory, as every
  waiver). There is no bare `na`.

Judgement items with no tool producer are **advisory notes,
not ticks**: `content_gap`, `angle_hook`, `story_review`,
`listening_check`, `seeding_shorts_plan`. They are recorded
as notes in the packet (an entry may carry `line_advisory`
text) and never block a seal or publication — an
agent-authored receipt for a judgement is self-attestation.
The same applies to the former `[attestation]` stage rules:
from Episode 19 zero attestation rules block; each is either
covered by a producer artifact below or advisory with its
recorded reason (`ADVISORY_ATTESTATION_REASONS`).

Record with `scripts/episode_state.py record ... --line-checklist FILE`
(JSON holding the stage's ticked items).

## The line

Stations in order; the state stage that seals each station in
parentheses. Detail rules stay in `docs/STAGE_RULES.md`; this
file is the one ordered line and names the evidence each tick
must bind.

### 1. Topic + demand (`topic`)
- [ ] `demand_evidence` — exact target query + dated, typed,
      hash-bound autocomplete / Trends / outlier artifacts
      (rule T6; evidence: one of the Gate-1 script outputs
      `timeledger.gate1-autocomplete.v1` /
      `timeledger.gate1-trends.v1` /
      `timeledger.gate1-outlier.v1` bound in the topic
      entry's `demand_evidence`).
      Routes: `scripts/gate1_autocomplete.py`,
      `scripts/gate1_trends.py`, `scripts/gate1_outlier.py`
      (small-channel videos far above their subscriber base)
      and the per-candidate `scripts/gate1_topic_check.py`;
      routes and limits in docs/CAPABILITIES.md.
- [ ] `catalogue_updated` — series catalogue updated: topic
      committed as `in_production` for this episode, queue
      head is the next episode (evidence: the
      series-catalogue snapshot file itself, preserved in
      the packet).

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
      a transcript/comments artifact bound in the
      `comparison_evidence` record).
- [ ] `titles_3` — 3 query-first titles (evidence: the titles
      file itself — publication-package section 1 shape,
      3 distinct numbered quoted titles).
- [ ] `thumbnails_3` — 3 thumbnails made by the agent in
      Google Flow (Nano Banana 2.1, 16:9, x4; every prompt
      contains "YouTube Thumbnail"; 3 prompts = 12 images;
      best image per thumbnail picked; text typeset by the
      agent at exactly 1280×720). Three concepts are always
      prepared; Test & Compare only at ≥3,000 expected
      impressions, else the single best query-first
      title+thumbnail pair ships (evidence: the 3 thumbnail
      image files themselves, each measured 1280×720
      PNG/JPEG from its header).

Advisory notes at this station (never ticks): `content_gap`
(gap table: covered / missed / our primary-source angle) and
`angle_hook` (angle in one line + opening hook).

### 3. Research verified → text lock (`text_lock`)
- [ ] `claims_verified` — every claim and number in the text
      verified against its primary source BEFORE the lock;
      unresolved claims are zero or explicitly removed
      (evidence: the X8 `timeledger.claim-verification.v1`
      artifact bound in the text_lock entry, binding the
      claim ledger, one preserved source snapshot + quoted
      pinpoint per source, spelled-out figures and bare
      years and comparisons accounted — STAGE_RULES X8).
      This station exists so a wrong figure dies here, not
      after render.
- [ ] `quotes_verified` — every verbatim quotation an exact
      substring of its cited source; quotes_plan declared
      (X5/X7; evidence: the `quotes_plan` JSON list bound in
      the entry evidence — each quote a passage of the
      locked narration with a real source locator).

Advisory note: `story_review` (independent story-craft
review sheet, every FAIL fixed/re-reviewed or waived; X1/X2).

### 4. Narration (`voice`)
- [ ] `single_take` — one whole take, Charon, style exactly
      "Investigative, conversational" (V1–V4; evidence: the
      `tts-journal.jsonl` dispatch journal bound in
      `checks.tts_journal` — exactly one main DISPATCH
      naming model `gemini-3.8-flash-tts`, voice Charon and
      the settled style, exactly one completed main take).
- [ ] `alignment_checked` — alignment verified, impossible
      ASR words excluded and counted (V7; evidence: the
      sealed `narration-alignment/1` artifact bound in
      `checks.narration_alignment`, chained to the locked
      narration hash).

Advisory note: `listening_check` (internal listening check;
V5). Order at this station: narration is synthesized and
aligned before the voice stage seals.

### 5. Images + scenes + sample (`scene_sample`)
- [ ] `images_licences` — every image's licence binds from
      the ORIGINAL source page only (D4; evidence:
      `pool.json` itself — every asset's `license` on the
      D4 allowlist with a real `license_provenance` locator,
      and the pool hashing to the bound preflight record's
      `pool_sha256`). Arkivism (arkivism.com) is searched as
      the discovery front-end before archive-by-archive
      hunting and `arkivism_searched: Y/N` is recorded in
      the pool record (N only with the reason) as an
      advisory note; Arkivism's public-domain label is a
      pre-filter, never proof.
- [ ] `scenes_built` — full scene set built: counting number
      cards, eye-aimed zooms, readable labels, music bed
      covering the whole film (evidence: the
      `still_preflight` record bound into the stage entry —
      layer verdicts, shotlist/pool/cues hashes, self-hash
      true; its endcard layer carries the next-episode
      question, D9).
- [ ] `sample_built` — one-path full-mix samples + stills
      measured by the deterministic machinery (D12;
      evidence: the `timeledger.samples-completion-manifest.v1`
      completion manifest).
- [ ] `factual_pass` — fresh-eyes factual pass over the
      samples: every on-screen date, figure, name, EndCard
      promise (D16; evidence: the factual-review triage
      whose hash the entry's review record binds).

### 6. Render + final checks + cold review (`full_render`)
- [ ] `render_complete` — full render via GitHub Actions,
      deterministic encode (evidence: the full-render
      record the stage entry binds, naming the film
      deliverable hash and binding its machine run record).
- [ ] `final_checks` — final gates on the exact film bytes:
      film integrity, word-sync, framing (evidence: the
      render run record bound in the full-render record —
      its `gate_outcomes` carry exactly one
      `final_gates:final` PASS naming the exact film hash).
- [ ] `cold_review` — independent cold pass over the exact
      film, run by the agent itself (one 480p ~17 MB copy
      for all reviewers; the owner is never handed a link or
      prompt to run), every finding triaged (F7; evidence:
      the cold-review triage whose hash the entry's review
      record binds).

### 7. Owner viewing → publish (`final_package`)
Order at this station (Batch 3): private viewing upload
first (captions attached and read back; the caption hash
binds in the full-render record until final_package seals),
then owner viewing and approval, then the Studio/API
read-back, then the final_package seal, then
`set-visibility` schedules Tue/Thu/Sat 16:00 ET — which
re-verifies every stage, the release recompute and the slot
before any visibility change.

- [ ] `owner_viewing_approval` — private film delivered with
      the defects list in the same message; approval
      evidence is the **verbatim owner approval message
      text + its date + the exact film sha256**
      (`timeledger.owner-approval.v1`), recorded only from
      an actual owner message in chat. There is no
      who-string check. Honestly stated: the repo alone
      cannot authenticate the message's origin — the chat
      record is the audit trail. What the schema refuses is
      an agent-typed approval with no quoted owner message.
- [ ] `publish_scheduled` — private upload standing ready to
      schedule (evidence: the `youtube_upload_record` the
      upload tool wrote — video_id, video/checked hashes
      binding the exact film, private, captions hash bound
      from the read-back). The scheduled slot itself is
      enforced by `set-visibility` (Tue/Thu/Sat 16:00 ET,
      single query-first title unless Test & Compare clears
      3,000 expected impressions); never upload directly as
      public.
- [ ] `studio_order` — Studio state verified by read-back
      (evidence: the `youtube_studio_readback` record from
      `youtube_upload.py studio-readback` — videos.list +
      captions.list: same video_id as the upload record,
      title, privacy, serving thumbnails, serving non-ASR
      English caption track). base custom thumbnail FIRST,
      then Test & compare (only at ≥3,000 expected
      impressions), location United States, recording date
      on publication day only (Studio rejects a future
      recording date), guide comment posted and pinned —
      the Studio-only facts the API does not serve are
      advisory notes, verified by reopening the edit page;
      all Studio work is the agent's, the owner is never
      asked to click these.

Advisory note: `seeding_shorts_plan` (Quora/Reddit seeding
scheduled browse-wait-post + Shorts planned from this
episode in the daily 16:20 ET rotation).

Evidence/design packs for external agents are not a line
item (conditional work, no per-episode producer): the rule
stands as STAGE_RULES P6 — every pack is committed into the
repo (`docs/audit/<pack-name>/`), the prompt names the repo
path and commit and tells the agents to fetch the files
themselves, and pack files/zips are never sent to the owner
as chat attachments.
