> Scope: status. Active rules: docs/RULES.md.

# Advisor handoff

Decisions and ordered open work. For live heads, branches and releases, check GitHub. Active rules are in `docs/RULES.md`; the lesson journal is `TOOLCHAIN/RULES/experience-journal.jsonl`.

## Decisions

- Phase 1 completed an end-to-end new-topic rehearsal: the private `rehearsal-02-handoff-v3` release contains the verified v3 handoff. This is evidence for that rehearsal, not a guarantee for all future topics.
- Phase 2 uses the isolated lean render path for v3 handoffs (S50): ready Remotion templates, four delivery checks, and owner plus Gemini review after each video round. The private first result is `test-rehearsal-02-lean`. Owner-reported feedback: "Almost everything is good, but it keeps doing repeated zooms. It has no transitions either."
- Owner-reported: round 2 was sent to Studio as `task/lean-render-2`, requesting varied motion, cross-dissolves, cropped scanner borders, smaller captions, a static end card naming institutions, and URLs in release notes. No `test-rehearsal-02-lean2` release or remote `task/lean-render-2` branch was found at verification; check GitHub for live state.
- The four separate hash-chained Phase 1 owner approvals remain: Text Lock, exact audio plan, listening and exact export hashes. The content-derived approval design was stopped: Kit Builder `task/content-approvals` remains unmerged history; lessons L203–L205 describe the gaps.
- Owner-reported free-tier decision, provided verbatim in translation: "I always use free plans and I am never charged. If the daily maximum is used up, it does not matter to me; I have credit again the next day." Provider use is free tiers only; request caps remain in code because the platform review declined removing them. The agent sets each run's caps at the provider's verified free-tier daily limit, without asking the owner for amounts. The actual account-specific limits and existing default values have not been verified to match; do not assume a free-tier setting guarantees no charges.
- Owner-reported licensing preference, provided verbatim in translation: "I work alone; do not worry so much about licences." It does not waive the active asset and tool licence rules. Image source URLs remain recorded for credits and release notes.
- Studio `task/photo-template` is unmerged history at `630ed3f`: the label-gate approach did not produce a video. Its last recorded blocker was rejection of a valid institutional record URL before rendering.

## Ordered open work

1. Finish lean round 2; obtain owner and Gemini reviews and iterate template parameters until the owner says it is good. The current lean source-URL check verifies video credits, while S50 requires URLs in release notes; ensure the fourth S50 check covers the release notes before delivery, without adding a fifth check. The first release notes list all five source URLs.
2. Then add scene types one at a time to the lean path from ready templates: map, timeline, comparison and document. Each gets a video round.
3. Run Rehearsal 03: a 60–90 second video on a new topic through Phase 1 and the lean path.
4. Before any public video, confirm the Remotion licence for a single person. No public publication is authorized by this handoff.
5. If Kit Builder must change code shared with the frozen EP2 producer, first isolate that producer (L194–L198, L204).
6. Reconcile the existing per-run consent interface without bypassing platform controls: `front consent` requires a numeric quota grant and research requires it to cover its reservation; the exact audio plan presented for approval also contains an ASR request maximum. The code is unchanged. Verify provider/account free-tier limits before setting caps; never assume the current defaults equal the daily limits.

## Backlog

- Owner-reported historical Studio `npm ci` finding: 12 high npm vulnerabilities; do not run `npm audit fix`. Not independently re-audited here.
- 91 known legacy test failures/errors in the Kit Builder main baseline.
- The 25-cent thrift-stamp claim remains unverified; do not treat it as established.
