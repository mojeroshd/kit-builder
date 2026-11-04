## v17 — Adaptive duration precedence for NEW episodes
9–10 minutes (540–600s) is a planning reference, NOT a duration/word/beat quota. Start with the shortest COMPLETE narrative fulfilling one audience promise: event, causal mechanism, and evidence boundary. Expand only to fix a named comprehension loss, resolve a consequential question, change the meaning of evidence, or allow purposeful visual comprehension. Remove repetition and tangents; split two independent promises instead of compressing both. Never stretch audio, add filler holds, speed-read, or authorize another synthesis just to hit a clock.
Before Checkpoint B and audio, the operator authors the actual-script-bound `.duration-plan.json` under ADAPTIVE_DURATION.md. Every beat needs its new understanding and loss-if-removed; all non-overlap holds and the ending are counted. Justify shorter/reference/longer and assess scope splitting. Independent B audit must bind `duration_plan_sha256`; local structural readiness is NOT semantic approval. New Text Lock and new governed audio planning enforce this.
New hosts use `duration_policy=adaptive-understanding.v1`. Actual decoded narration is assessed against the PRE-audio budget; deviation requires independent, exact-audio/plan-bound editorial reassessment, not automatic regeneration or repeated owner approval solely for duration. Final encoded clock includes the intentionally implemented ending; existing permissions, actual listening/AV review, immutable masters and two-request budget remain. Existing frozen hosts/locks keep their old contract; do not migrate accepted outputs. Legacy 15–20min/2070-word floors and 10–<15min short exceptions below are compatibility ONLY, not current episode targets. See ADAPTIVE_DURATION.md.

# C10 bounded authored-SVG and short-runtime compatibility

The default final narration identity remains 15–20 minutes. The existing longer test exception up to 25 minutes is unchanged. No automatic short-duration waiver exists.

Only the explicitly selected and otherwise validated `authored-explanatory-svg@1` host can opt into `meta.json.runtime_exception` with exactly these fields:

```json
{
  "mode": "owner-approved-short@1",
  "reason": "Explicit story-specific reason without content padding",
  "duration_seconds": 782.68,
  "audio_sha256": "ACTUAL_MASTER_SHA256",
  "owner_consent": {"file": "out/short-runtime/owner-consent.json", "sha256": "ACTUAL_CONSENT_SHA256"}
}
```

The short exception is bounded to 600 seconds through less than the normal minimum (900 seconds). The decoded duration, timing duration, master bytes and explicit owner consent must match. Consent must be project-local under `out/`, not a symlink or escaping path, and include `scope=short-runtime-final-render`, a nonempty `verbatim_user_message`, `publication_authorized=false`, `approved_duration_seconds` equal to the approved duration, and the same `audio_sha256`. Changing any bound evidence fails closed. This record is retained conversational consent, not a cryptographic owner signature.

Only seven legacy support files cease to be mandatory for the SVG profile: `src/theme.ts`, `src/data/thumbnails.json`, `src/lib/formatMetric.ts`, `public/fonts/InterVariable.woff2`, and `src/cinema/{index.ts,CinemaShot.tsx,direction.ts}`. Other common file requirements, actual imported-master adapter/clock checks, profile validation, pins, structural SVG checks, numerical meaning checks, reading checks, reviewed-estimate policy and media review remain enforced. Legacy-profile file requirements are unchanged. No unused template files or fake font assets are added to make a gate pass.

This correction does not approve publication or convert estimated times or exact numeric anchors to measured/verified values. It does not modify the accepted Episode 1 archive or any historical evidence. It is maintained in a separate canonical toolchain copy.

## Upstream planned-short selection
Before text validation optionally supply adjacent 01_SCRIPT.short-plan.json. Required fields:
mode:planned-short@1, spoken_sha256, script_content_sha256, planned_seconds in [600,900),
result:PASS, distinct reviewer_id/producer_id, and completeness/payoff/pacing objects each
with result:PASS and a meaningful basis. Compute content identity via script_locks.content_sha.
This replaces only the incompatible 2070-word floor; maximum word count and all other text
checks remain. A plan is not a measured runtime, audio acceptance or owner final consent.
The exact consumed audio SHA, full decoded duration, supported profile, explicit duration-bound
owner consent and final runtime checks remain mandatory and unchanged downstream.
