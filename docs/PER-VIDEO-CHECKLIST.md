# Per-video checklist — presented before text lock (owner order 2026-12-10)

Before text lock on every episode, present this checklist to the
owner. Every item is either **done, with its evidence named**
(file, record, or link), or **explicitly not done, with the
reason**. A silent gap fails the checklist; text does not lock
over an unexplained item. Authority: `docs/DECISIONS.md`,
2026-12-10 entries (search-first + demand evidence, December
orders, per-video checklist).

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
      such.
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
- [ ] **Shorts plan.** The Short(s) planned from this episode:
      standalone moment, hook in the first 2 seconds, span on a
      caption-cue boundary, publish slot in the daily 16:20 ET
      rotation.
