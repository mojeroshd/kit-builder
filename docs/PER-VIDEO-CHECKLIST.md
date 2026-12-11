# Per-video checklist — presented before text lock (owner order 2026-12-10)

Before text lock on every episode, present this checklist to the
owner. Every item is either **done, with its evidence named**
(file, record, or link), or **explicitly not done, with the
reason**. A silent gap fails the checklist; text does not lock
over an unexplained item. The ordered line this checklist sits inside is `docs/PRODUCTION-LINE.md` (machine-enforced from Episode 19). Authority: `docs/DECISIONS.md`,
2026-12-10 entries (search-first + demand evidence, December
orders, per-video checklist).

- [ ] **Claim verification complete (X8, from E19).** Every claim
      and number in the narration checked against its source
      BEFORE lock; the typed claim-verification artifact
      (`timeledger.claim-verification.v1`, bound to the locked
      narration hash, verdicts supported/corrected/removed, no
      unresolved) named. The text_lock seal refuses without it.
- [ ] **Topic + exact query + demand evidence.** The topic, the
      exact target query a viewer types, and the Gate-1 demand
      evidence recorded before lock: YouTube autocomplete
      completions (`scripts/gate1_autocomplete.py`), Google Trends
      direction (`scripts/gate1_trends.py`), outlier evidence
      (`scripts/gate1_outlier.py`; small-channel videos far above
      their subscriber base) and the per-candidate topic check
      (`scripts/gate1_topic_check.py`) — each dated output file
      named. Missing or negative evidence is stated, not dressed
      up. Routes and limits: docs/CAPABILITIES.md.
- [ ] **Competitor comments read.** Top competitor videos for the
      exact query — no three-video cap — with transcripts
      (`scripts/transcript_fetch.py` into the packet, typed
      SHA-256 manifest) and top comments read
      (`scripts/comment_mining.py`, the standing route, 1 quota
      unit per video); audience wants/requests/corrections noted.
      A competitor set with no comment evidence is recorded as
      such. From episode 19 the comparison seal enforces the
      per-competitor floor (docs/STAGE_RULES.md, M1): every
      selected competitor is named in the entry's
      `comparison_evidence` with its transcript (or recorded
      no-captions record) and its commentThreads comments
      artifact + recorded count (zero recorded as zero) —
      run `comment_mining.py` per competitor, not once for
      the set.
- [ ] **Content gap.** The gap table row: what top videos cover,
      what they miss, what our primary-source angle adds.
- [ ] **3 query-first titles.** Three titles written around the
      exact query, each paired with its thumbnail angle.
- [ ] **3 thumbnails.** Three thumbnails made by the agent in
      Google Flow (the Flow/Gemini Pro account, Nano Banana 2.1,
      16:9, x4; every prompt contains "YouTube Thumbnail";
      3 prompts = 12 images; best image per thumbnail picked;
      text typeset by the agent at exactly 1280×720) — or, where
      images follow text lock, the three prompts/angles recorded
      here and the images checked against this list when made.
      Test & Compare is started only if the video can plausibly
      reach 3,000 impressions in the test window; below that, the
      single best pair ships (DECISIONS 2026-12-10).
- [ ] **Angle + hook.** The episode's angle in one line and the
      opening hook, fed by the competitor/gap evidence above.
- [ ] **Image stage — Arkivism searched.** At the image stage,
      Arkivism (arkivism.com) is searched as the discovery
      front-end before archive-by-archive hunting, and the pool
      record states it explicitly: `arkivism_searched: Y/N`
      (N only with the reason). Arkivism's public-domain label
      is a pre-filter, never proof: every image's licence binds
      from the ORIGINAL source page only, never from
      Arkivism's label. Checked here as a standing item so it
      cannot silently drop out of the image stage; evidence is
      the pool record named when the images are made.
- [ ] **Studio post-upload order.** Checked at upload/publication
      as a standing item: base custom thumbnail FIRST, then
      Test & compare, location United States, recording date on
      publication day only (Studio rejects a future recording
      date), guide comment posted and pinned — in that order,
      verified by reopening the edit page. All Studio work is
      the agent's; the owner is never asked to click these.
- [ ] **Packs in GitHub.** Any evidence/design pack for external
      agents is committed into the repo
      (`docs/audit/<pack-name>/`); the prompt names the repo
      path and commit and tells the agents to fetch the files
      themselves. Pack files/zips are never sent to the owner
      as chat attachments.
- [ ] **Shorts plan.** The Short(s) planned from this episode:
      standalone moment, hook in the first 2 seconds, span on a
      caption-cue boundary, publish slot in the daily 16:20 ET
      rotation.
