> Scope: status. Active rules: docs/RULES.md.

# Advisor handoff

Decisions and ordered open work. For live heads, branches and releases, check GitHub. Active rules are in `docs/RULES.md`; the lesson journal is `TOOLCHAIN/RULES/experience-journal.jsonl`.

## Decisions

- The lean document scene is locked at Studio main 2eac77551e7a22880c265b8fd449f4252b2a8be7 (private test-rehearsal-01-lean-doc3): full-width cover, vertical tilt, scanner edges cropped, 0.88 caption box on documents, gold C highlight 0.65 over the complete clause, abutting bands, soft bottom fade. Accepted by the owner on 2026-11-07.
- The lean photo template is locked at Studio main 62a01ff1ba0d50487e623fee5dde39c2aaa70f4a (private test-rehearsal-02-lean4): full-frame cover; text-heavy posters at cover scale with vertical tilt only; photos keep their round 3 moves; one fixed lower-third caption; 0.5 s dissolves; static 3 s institution end card; source URLs in release notes. Owner and Gemini accepted it on 2026-11-07. Change it only for a new owner complaint.
- Ready sources to search first before designing any scene (A16, S30): calesthio/OpenMontage (AGPL-3.0; documentary-montage pipeline, adopted for the photo template); Vincentwei1021/video-talkcraft (licence unclear, ideas only); Remocn/remocn (MIT; transitions, backgrounds, scenes); iart-ai/motion-skills (MIT; data-viz and explainer skills); zhuyansen/awesome-claude-video-skills (curated list); JuneYaooo/rea-video (reverse-engineers a reference video; paid-provider need unverified). Read at most three per round and render within the round.
- Owner-supplied Gemini review of lean4: "This now looks and feels like a professional historical documentary"; remaining items are "minor polish only". Owner decision, verbatim in translation: "In my view it is good. I trust you and Gemini; I agree with whatever you decide. Always tell Gemini to deliver its analysis inside a simple plain code block."
- Phase 1 completed an end-to-end new-topic rehearsal: the private `rehearsal-02-handoff-v3` release contains the verified v3 handoff. This is evidence for that rehearsal, not a guarantee for all future topics.
- Phase 2 uses the isolated lean render path for v3 handoffs (S50): ready Remotion templates, four delivery checks, and owner plus Gemini review after each video round. The private first result is `test-rehearsal-02-lean`. Owner-reported feedback: "Almost everything is good, but it keeps doing repeated zooms. It has no transitions either."
- Historical, owner-reported: round 2 was sent to Studio as `task/lean-render-2`, requesting varied motion, cross-dissolves, cropped scanner borders, smaller captions, a static end card naming institutions, and URLs in release notes. At the earlier verification, no `test-rehearsal-02-lean2` release or remote `task/lean-render-2` branch was found; the later lean3 and lean4 results supersede that status.
- The four separate hash-chained Phase 1 owner approvals remain: Text Lock, exact audio plan, listening and exact export hashes. The content-derived approval design was stopped: Kit Builder `task/content-approvals` remains unmerged history; lessons L203–L205 describe the gaps.
- Owner-reported free-tier decision, provided verbatim in translation: "I always use free plans and I am never charged. If the daily maximum is used up, it does not matter to me; I have credit again the next day." Provider use is free tiers only; request caps remain in code because the platform review declined removing them. The agent sets each run's caps at the provider's verified free-tier daily limit, without asking the owner for amounts. The actual account-specific limits and existing default values have not been verified to match; do not assume a free-tier setting guarantees no charges.
- Owner-reported licensing preference, provided verbatim in translation: "I work alone; do not worry so much about licences." It does not waive the active asset and tool licence rules. Image source URLs remain recorded for credits and release notes.
- Studio `task/photo-template` is unmerged history at `630ed3f`: the label-gate approach did not produce a video. Its last recorded blocker was rejection of a valid institutional record URL before rendering.

## Ordered open work

1. Photo template done (see Decisions).
2. Then add scene types one at a time to the lean path from ready templates: map, timeline, comparison and document. Each gets a video round.
3. Run Rehearsal 03: a 60–90 second video on a new topic through Phase 1 and the lean path.
4. Before any public video, confirm the Remotion licence for a single person. No public publication is authorized by this handoff.
5. If Kit Builder must change code shared with the frozen EP2 producer, first isolate that producer (L194–L198, L204).
6. Reconcile the existing per-run consent interface without bypassing platform controls: `front consent` requires a numeric quota grant and research requires it to cover its reservation; the exact audio plan presented for approval also contains an ASR request maximum. The code is unchanged. Verify provider/account free-tier limits before setting caps; never assume the current defaults equal the daily limits.
7. Part 2: publish a v3.1 handoff for rehearsal-02 and have Studio pin and consume it.

## Backlog

- Photo template polish, only if the owner asks: shot 5 interest line sits behind the caption until its fade; shot 4 tilts past the stamp grids; shot 2 bottom words behind the caption; caption text hard-swaps mid-dissolve. Shot 3 band photo only partly matches its sentence; a better 1917-1918 Liberty Loan advertising or sales image would fit.
- Owner-reported historical Studio `npm ci` finding: 12 high npm vulnerabilities; do not run `npm audit fix`. Not independently re-audited here.
- 91 known legacy test failures/errors in the Kit Builder main baseline.
- The 25-cent thrift-stamp claim remains unverified; do not treat it as established.
