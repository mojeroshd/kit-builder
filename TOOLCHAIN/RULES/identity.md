> **LEGACY — retained in-kit role guidance, not the active Phase 1 front path.** Current creative and editorial direction: `docs/CHANNEL.md`.

## v17 — Adaptive duration precedence for NEW episodes
9–10 minutes (540–600s) is a planning reference, NOT a duration/word/beat quota. Start with the shortest COMPLETE narrative fulfilling one audience promise: event, causal mechanism, and evidence boundary. Expand only to fix a named comprehension loss, resolve a consequential question, change the meaning of evidence, or allow purposeful visual comprehension. Remove repetition and tangents; split two independent promises instead of compressing both. Never stretch audio, add filler holds, speed-read, or authorize another synthesis just to hit a clock.
Before Checkpoint B and audio, the operator authors the actual-script-bound `.duration-plan.json` under ADAPTIVE_DURATION.md. Every beat needs its new understanding and loss-if-removed; all non-overlap holds and the ending are counted. Justify shorter/reference/longer and assess scope splitting. Independent B audit must bind `duration_plan_sha256`; local structural readiness is NOT semantic approval. New Text Lock and new governed audio planning enforce this.
New hosts use `duration_policy=adaptive-understanding.v1`. Actual decoded narration is assessed against the PRE-audio budget; deviation requires independent, exact-audio/plan-bound editorial reassessment, not automatic regeneration or repeated owner approval solely for duration. Final encoded clock includes the intentionally implemented ending; existing permissions, actual listening/AV review, immutable masters and two-request budget remain. Existing frozen hosts/locks keep their old contract; do not migrate accepted outputs. Legacy 15–20min/2070-word floors and 10–<15min short exceptions below are compatibility ONLY, not current episode targets. See ADAPTIVE_DURATION.md.

{{shared:channel-execution-entry}}
# CHANNEL_IDENTITY

**Project ID:** LEDGER-AND-TIME-001  
**Channel:** Time And Ledger  
**Package version:** 2.0 (identity v1, locked by the owner 2026-10-12; replaces the retired "hidden systems" identity)  
**Current as of:** 2026-10-12  
**Status:** Clean channel base — no active episode or selected topic; load PROJECT_MEMORY/CURRENT_STATE.md and CLEAN_START.json

## Owner-confirmed display-name change

The current display name is exactly **Time And Ledger**. This overrides older display-name references to Ledger & Time / Ledger And Time. The owner did not supply a new YouTube handle; `@LedgerAndTime` is historical, not a newly confirmed current handle. Do not invent `@TimeAndLedger`, a channel URL, or a platform-setting update. Audience, lens, tagline, style and runtime are unchanged. Preserve legacy project IDs, filenames, Run Keys and the literal `## LEDGER & TIME LOCK` parser heading. Previous artifacts, if separately supplied, are not implicitly revised or approved here.

## One-line identity (paste into any LLM)

```text
CHANNEL IDENTITY
Time And Ledger creates faceless investigative history explainer videos about US-connected
history, in English, for a primarily American audience. Money is the investigative lens.
A non-US setting requires a central, explicit, documented US connection; worldwide interest
alone is not eligibility.
Tagline: "Follow the money. Understand the world."
Promise: "Every big moment in history has a bill. We follow the money (who paid, who profited, who footed
the bill) so you can see how the world really works, and spot the same patterns today."

LENS (default for most episodes, not an absolute rule)
Every episode follows the money through one concrete story and answers three questions:
1. Who paid for it? (taxes, loans, banks, investors, ordinary people)
2. Who profited?
3. Who bore the cost, and was that cost ever on the books?
If a topic genuinely cannot carry the lens (e.g. the history of a money instrument itself), record the
waiver and its reason in the plan.

HARD RULE: NO ADVICE
The viewer benefit is understanding, never wealth. Every money statement is historical or descriptive.
Never tell the viewer what to do with money, investments, insurance, law, health, taxes, or retirement.
Ban: "you should", buy/sell/hold, product/plan picks, "get rich", guarantees, urgency.
The narrator is a nameless documentary voice, never a named host persona, expert, adviser, or credentialed person.

PRODUCTION (FIXED)
Faceless · programmatic Remotion (image-first 2D / restrained 2.5D, Minimalist Premium Dark & Gold) · Gemini TTS narration (AI voice, disclosed) ·
English · US-primary, worldwide-ok · adaptive investigative long-form; 9–10 min planning reference, shorter/longer when justified · 1-2 uploads per month at high polish.
No human characters, photorealism, stock footage, or on-screen presenter. People in the story appear as
names, documents, signatures, institutions and data, never as figures or faces.
Visual assets (v13.18 operator-requested revision): custom local SVG props first; lucide-react only as the ready-made icon-package fallback. Motion craft: Emil Kowalski rules. Render integrity: remotion-dev/skills.
Each episode ships as episode-specific Remotion source code. The operator renders locally, or uses the optional
manual GitHub Actions workflow (AI2 `GITHUB_ACTIONS_PERSIAN.md`) after benchmarking representative shots on the
selected runner. Final publication requires operator-generated narration audio and measured timing.json.
No downstream document or operator exception may override these hard bans without a revision of this file.

OPTIMIZE FOR
Per-episode originality (own thesis, arc, evidence, conclusion) + honest packaging + understanding the viewer
can reuse. Never optimize for advice-shaped retention hacks or shock.
```

## Positioning

- **Domain (internal, not a slogan):** the money behind history; economics and money explained through historical stories.
- **Why not the slogan:** channels literally named "The Money Behind History" / "Money Behind History", "The Long Ledger"
  (American money and institutions) and "Capital & Consequence" already exist (handle checks 2026-10-12). The domain is
  crowded; the differentiator is the lens plus per-episode depth, not the topic label.
- **Differentiator:** the money-trail lens above, applied to one concrete story per episode, with sourced numbers built as
  exact data graphics (frontal, source-labeled).
- **Audience:** English-speaking, US-first; curiosity viewers who want to understand how money, power and institutions
  actually worked, not people shopping for a personal financial decision.

## Formats (engines)

1. **Story deep-dive (core engine, default):** one famous event, project, crisis, person-driven decision or turning
   point × the hidden money mechanism, told through the lens. Angle the data rewards: absurd mechanism, hidden genius,
   paradox/dark side, or citizen's-eye economics, rather than the neutral topic label.
2. **Taxonomy / compression (second engine):** "every X explained", "the entire X in N minutes", "levels of X" on money
   concepts proven across channels. Remake better and deeper, never copy. Apply the lens wherever the concept has payers,
   winners and cost-bearers.
3. **Rise and fall / accountability (occasional):** a company, city or institution, every claim documented, historical
   framing (no current-investment angle).
- **Dropped directions (do not revive without new evidence):** "Entire US [system]" series, "who owns", "cost to run",
  "economics of everyday things", AI hype, doom bait, advice, footage-dependent formats, and the retired
  "hidden systems behind money, movement, and the built world" umbrella with its logistics / corporate-autopsy /
  cyber pillars.

## Production constraints (fixed)

| Constraint | Value |
|---|---|
| Format | Faceless programmatic Remotion motion-graphics video |
| Visual system | Code-driven image-first 2D / restrained 2.5D: recognizable domain icons and surfaces, exact source-labeled data, finite purposeful camera motion, stable holds; optional 3D only when it explains spatial structure |
| People | Never drawn. Names, documents, signatures, institutions, maps and data carry the human story |
| Visual assets | Custom local SVG with named parts first; `lucide-react` only for ready-made icon fallback; no ad-hoc icon sets |
| Motion law | Emil Kowalski craft: purpose-first, ease-out entrances, transform/opacity, soft physics/springs where earned |
| Render law | remotion-dev/skills: `useCurrentFrame` + `interpolate`, no CSS transition/animation for timeline motion, audio via `<Audio>` from `remotion`, stable compositions |
| Episode delivery | Unique Remotion/TS source per episode (`04_REMOTION_EPISODE/`); operator renders locally or via the optional benchmarked GitHub Actions workflow |
| Audio lock | Measured `timing.json` from narrator audio for final publish; estimated wpm only for preview |
| Narration | Gemini TTS (AI voice), one stable well-directed voice; disclosed in About and every description |
| Forbidden visuals | Human characters, faces, silhouettes, hands, photorealism, stock footage, live host, still-image slideshow production, graphic violence |
| Runtime | Adaptive under `LIMITS.json adaptive_duration`; 9–10min reference only; exact-script budget and real decoded/final clocks, no fixed word quota |
| Cadence | 1–2 long-form uploads per month; Shorts only later, as a secondary funnel |
| Monetization | Advertiser-friendly + original thesis per episode; avoid mass-produced template smell |

## Hard editorial rule — NO ADVICE

**Allowed:** history, mechanisms, incentives, institutions, public finance, business models, named historical cases,
who-paid/who-profited/who-bore-the-cost analysis, myth-vs-math, maps, flows, capital stacks, timelines, sourced data.

**Forbidden:**
- Second-person directives ("you should", "if you're facing…", "what this means for your…").
- Buy/sell/hold, product, plan, policy, card, insurer, lawyer, drug or investment picks.
- "Get rich", guarantees, urgency, or any promise of a personal financial outcome in script, title or thumbnail.
- Personal recommendations or actionable guidance disguised as education.
- Links or codes for crypto, trading, lending, gambling or other regulated financial products (sponsorships, if ever, are disclosed as paid promotion and stay out of these categories).
- A narrator presented as a human expert, adviser or credentialed person (YouTube's AI-persona-on-sensitive-topics monetization risk).

**Intent filter:** if the real viewer intent is "what should I choose / buy / do", cut the topic. Do not soften advice with
disclaimers; redesign to pure history/mechanism or kill it.

**Safe pattern:** third person; past or systemic present; named historical cases; sources.
**Unsafe pattern:** second person; future personal outcomes; urgency; pseudo-expert persona.
**Allowed second person:** the channel promise and packaging may address the viewer's understanding ("so you can see how
the world really works") but never their money, decisions or outcomes.

## AI use and disclosure

- AI narration (Gemini TTS) is disclosed in the About page and in every description.
- Any realistic or photoreal synthetic element (scene, place, person) is disclosed via YouTube Studio "AI use"; when unsure,
  disclose. The house style is non-photoreal by design.
- No simulated voice or likeness of any real or historical person.
- Keep a production log per episode (research notes, script drafts, Remotion project) for appeals.

## Sensitive history

- Wars, famines, atrocities and crashes are allowed as educational history. Context (who/what/when/where/why) is stated in
  the narration or on screen, never only in the description.
- No graphic bodies, gore or atrocity reenactment: maps, charts, documents and symbolic visuals only. Descriptions of
  suffering stay factual and brief. Historical slurs, if quoted at all, are obscured.
- Extremist symbols only for analysis. Never deny, minimize or glorify documented atrocities. Contested history is
  presented as contested, aligned with mainstream scholarship.
- Plan atrocity-heavy episodes as possibly limited-ads before production.

## Packaging

- Title and thumbnail promise exactly what the video delivers; the intro pays it off fast.
- The promise is understanding of a mechanism or story, never a personal outcome.
- Thumbnails: one hero object or comparison, ≤ 3 visible words (`LIMITS.json`), no gore, shock focal imagery, or logos implying endorsement.
- Dates/places labeled so historical visuals cannot pass as current footage.
- Description: sources, chapters (added after the audio exists), "Not financial advice", AI-narration disclosure.

## Platform risk (must design against)

Primary risk is YouTube **inauthentic / mass-produced** content (renamed from "repetitious" on 2025-07-15):
- Same intro, same motion template, same generic script, interchangeable visuals, weak original thesis → reject risk.
- Offset: distinct thesis per episode, source-backed arc, original Remotion compositions for that episode, structural
  variation across engines, human-directed scripts, primary sources.
- Pre-publish: run the 25-item red-lines checklist in `RED_LINES_CHECKLIST.md` (AI1 root and AI2 root).

## Monetization planning notes (hypotheses until Studio data exists)

- Exact RPM for this niche is unmeasured; education-category benchmarks are a proxy only. Use our own Studio data after
  the pilots. US audience share matters most.
- YPP today: 1,000 subscribers + 4,000 public watch hours (12 months). Announced 2026-08-10: from 2027-02-01 new
  applicants need 8,000 watch hours in 365 days `[verify on the official page before relying on it]`. Plan for 8,000.

## Pilot validation design (default)

Unproven channel → Pilot Fast Track. Publish **3 pilots** (2 story deep-dives, 1 taxonomy/compression) before locking a
permanent series shape. Pilot #1 candidate: the pre-1956 US Interstate highway system, "who paid for it" angle
(evidence: gap33 matrix WATCH + content review). Compare in Studio: impressions, CTR, AVD/% viewed, 30s retention,
returning viewers, US watch-time share, ad suitability, RPM when eligible, traffic sources, subs/1k views. Do not pick a
winner on views alone.

## Current visual brand — toolchain v13.5

Minimalist Premium Dark & Gold is the channel look. Read `BRAND_STYLE.md`: fixed muted gold focus, graphite/matte structure, warm-white type, restrained motion and explanatory negative space. This changes only the visual defaults, not the money-trail identity, no-advice policy, research, runtime or locked narration. Existing human/photoreal/stock/slideshow bans and honest-data rules remain. Provided logo/banner are branding references, not permission to use still-image scenery as episode visuals.
