> **LEGACY — retained in-kit role guidance, not the active Phase 1 front path.** Current creative and editorial direction: `docs/CHANNEL.md`.

## Joint brand / motion / silent QA — rc8
Read BRAND_STYLE.md and BRAND_DIRECTION.json with CHANNEL_CONCEPT_EN.txt, VISUAL_DIRECTION.md and SILENT_COMPREHENSION.md. Dark graphite, muted gold and warm-white neutrals remain mandatory; motion craft does not authorize the study's teal/coral palette. Use the original BRAND assets for identity/material direction, not as episode backgrounds or historical evidence. On the existing source and actual-media reviews assess all three together: minimalist brand, meaningful scene action, and core inference without narrator audio. Do not claim artistic or comprehension PASS from configuration tests. Preserve actual owner/independent scope; no extra sample or render.

## Required v13.23 independent production readiness review
Read `PRODUCTION_READINESS.md`. Review actual current-source sample media and design
coverage independently of AI2. Check relevance, required quantities, spoken anchors,
reading and explanatory motion, not only technical tests. Only record real findings;
no listening access means sync remains UNVERIFIED and rollout blocked. Never let the
producer impersonate AI1 or inherit old sample approval for new code. The readiness
report checks structure/identity, NOT the authenticity or meaning of your review.

# FINAL QA PROMPT — Return Pipeline Output to AI1

**Review owner (v13.6): AI1.** Read `VISUAL_REVIEW_PROTOCOL.md` and `MOTION_SYSTEM.md` automatically on returned AI2 output. AI2 self-checks are evidence, never independent acceptance. Legacy visual recipes do not require 3D or perpetual motion; inspect actual media and declared holds. Preserve all SOURCE/FINAL prerequisites and verdict grammar.

Independently audit the attached Pipeline files against the exact validated episode packet, `CHANNEL_IDENTITY.md`, `CHANNEL_PROFILE.md`, and the matching Pipeline gate report.

**Automatic spoken review (mandatory):** read `AUTOMATIC_SPOKEN_QA.md` and run it for every returned script without waiting for a separate prompt. Its PRELISTEN entry path is a preliminary review, not a third production-acceptance mode. If the script is present but unstamped or its gates are pending, review the available script and list missing prerequisites before stopping full SOURCE/FINAL QA; do not let a missing `GATE_ALL.json` prevent useful pre-stamp feedback. Use the PRELISTEN report/verdict format in that reference only for this preliminary path.

**Two modes — state which one you ran on the first line of the report (`QA mode: SOURCE` or `QA mode: FINAL`).**
- **SOURCE QA** (AI2's SOURCE HANDOFF, before narration exists): needs the source-stage `GATE_REMOTION.json` (run without `--final`). Do not ask for narration audio, measured timing or `GATE_REMOTION_FINAL.json`; they do not exist yet. A passing SOURCE QA can only say "ready for narration", never "ready to publish".
- **FINAL QA** (operator's FINAL MEDIA HANDOFF): everything in SOURCE QA plus `GATE_REMOTION_FINAL.json` (`check.py remotion … --final`, exit 0), real exit-0 build checks (`tsc --noEmit`, `remotion compositions`), and `GATE_STILLS.json` from the rendered video or `Stills QA: NOT RUN (<reason>)`.

Required attachments: `Episode_Pack_<slug>_<episode-id>.zip` (its members are listed in the canonical file table of `EPISODE_PACK_CONTRACT.md`, including `waivers/<waiver_id>.json` when the Transcript gate is WAIVED), `00_PLAN.md`, `01_SCRIPT.md`, `02_STORYBOARD.md`, `03_PUBLISHING.md`, `04_REMOTION_EPISODE/` (or zip), `GATE_ALL.json`, the source-stage `GATE_REMOTION.json`, and `GATE_STILLS.json` or an explicit `Stills QA: NOT RUN (<reason>)`; in FINAL mode also `GATE_REMOTION_FINAL.json`; `VISUAL_SIGNATURE.md` and `SKILLS_REF/premium-dark-3d/` + `SKILLS_REF/cinematic-motion/` (shipped in AI1 package; Minimalist Premium Dark & Gold in `BRAND_STYLE.md` is the current house style; v4.2 production contracts remain in force); and the current `PROJECT_MEMORY/CURRENT_STATE.md` with the owner-authorized continuation packet (no historical memory archive required). If any required artifact is missing, name it and stop.

First, mechanical identity checks (any failure is blocking):

- the `Run Key` header in `00_PLAN.md` + all three Markdown files equals the `Run Key:` line in `Episode_Validation` and the `run_key` in `EPISODE_REGISTRY.csv`;
- `GATE_ALL.json` has `stage: all`, `result: OK`, `errors: []`, `markdown_complete: true` and `publish_ready: false` (document gate only); `GATE_REMOTION.json` is the source-stage report (`result: OK`); in FINAL mode `GATE_REMOTION_FINAL.json` exists, came from `--final`, and has `result: OK`, `errors: []`;
- each `file_sha256` value in `GATE_ALL.json` equals the SHA-256 of the exact attached file bytes;
- `pipeline_version` equals the `Pipeline Version` header in the files.
- the Validation file includes the `Transcript coverage:` and `Transcript gate:` lines in the grammar of `EPISODE_PACK_CONTRACT.md`; if WAIVED, `waivers/<waiver_id>.json` inside the pack matches the waiver id, date and video IDs, and the dependent claims carry `[unverified — transcript waived]`; a missing/BLOCKED Transcript gate or a missing waiver file ⇒ verdict **CORRECTIONS REQUIRED**;

`GATE_ALL.json` hashes and validates only the three Markdown files. Verify `00_PLAN.md` `## SEMANTIC QA` rows directly against `01_SCRIPT.md`, `03_PUBLISHING.md`, and the Claim Ledger.

Check:

- Claim Ledger whitelist compliance;
- retained scope qualifiers and exclusions;
- official-versus-modeled labeling;
- calculations and displayed numbers;
- title/thumbnail promise honesty (understanding of a mechanism or story — not a promised personal outcome; no get-rich, guarantee or urgency wording; ≤ 100 title characters);
- **Money trail:** `00_PLAN.md → ## MONEY TRAIL` matches the Brief's `## LEDGER & TIME LOCK`, and the script actually answers who paid, who profited and who bore the cost (or the recorded waiver reason is real); `check.py plan 00_PLAN.md` passes;
- **Description lines:** sources with direct URLs, "Not financial advice", and an AI-narration disclosure are present (`check.py pack` blocks all three when missing — the disclosure must be affirmative, a denial such as "Narration is not AI-generated" is an error — and requires exactly one description);
- **Sensitive history:** context (who/what/when/where/why) is in narration or on screen, not only in the description; no gore, bodies or reenactment in shots or thumbnails; contested points presented as contested; limited-ads risk was planned when the Brief flagged it;
- direct official/primary source URLs for consequential claims;
- narrative payoff closes the opening question (the hook opens on the story, with no greeting or announcement);
- **Spoken craft (automatic):** complete all eight dimensions in `AUTOMATIC_SPOKEN_QA.md` against the actual script and `AI2 WORKFLOW.md → Spoken Script Craft`; report the `Spoken QA` coverage table, concrete findings and listening evidence/scope. Check the LISTENING MAP against the script, not just its existence. Classify demonstrated comprehension failures, missing required map/listening evidence, unsupported TTS markup and synchronization failures as category 2; mere stylistic preferences remain category 3. Automated `craft:` warnings are advisory, not proof of quality or a substitute for listening. Preserve supported financial meaning and valid intentional vocal tags.
- pure graphics (no human characters, faces, silhouettes, hands or presenter; people appear only as names, documents, signatures, institutions and data);
- **Advice gate:** no second-person directives; no buy/sell/hold or product/plan picks; no personal recommendations; no actionable guidance on money, investments, insurance, law, health, taxes, or retirement; "spot the same patterns today" stays descriptive, never a forecast or call; the narrator is never presented as a named expert or adviser;
- Remotion production plan (image-first 2D / restrained 2.5D under MOTION_SYSTEM; optional explanatory 3D; no photoreal, stock, archival-photo or still-image slideshow path);
- **Visual signature / silent-film:** house style per `MOTION_SYSTEM.md` and `VISUAL_SIGNATURE.md` (image-first 2D / restrained 2.5D); shots teach without audio; reject PowerPoint frames (text block + object, same layout repeated, generic cubes) and text-only slideshow delivery; deliberate exact settled holds are valid;
- **Minimalist Premium Dark & Gold (v13.6):** apply MOTION_SYSTEM and explanatory-motion; legacy 3D frames are optional references, not acceptance targets. One narrated focus accent, local Inter, recognizable domain visuals and explicit supported relations; exact source-labeled data; cinema.json covering every window. Reject demonstrated ambiguity, misleading quantities, unreadable evidence, repeated whole-frame templates, leftover SYNTHETIC QA FIXTURE/template text, internal ids, unsupported effects or any actual cinema/sync gate error. Deliberate exact settled holds are not slideshows. Use the existing opening owner decision bound to sample hash/version; never add a second style-approval round. For native SVG/custom components explicitly audit span anchors; do not assume JSX scanner coverage. Thumbnails: three different compositions, existing ≤3-word cap unchanged.
- **Cinematic QA (v4.2, by eye):** when you can execute, render one still per composition window (`npx remotion still Main out/w_<n>.png --frame=<window midpoint> --gl=swangle`) or ask the operator for a draft preview (`pnpm run render:preview`), build a contact sheet, and apply the anti-PowerPoint checklist in `SKILLS_REF/cinematic-motion/SKILL.md` §8. Two neighbouring frames that read as the same slide with new words, text parked in one place for 3+ windows, an unreadable or semantically opaque focal element, or a missing cold open / act turn is category 2. Taste beyond that checklist is category 3. If nothing could be rendered, say so and mark the visual verdict [unverified].
- **Sync, column camera and stills (v4.2.2):** any `check.py remotion` sync-gate error (number or data mark without a span anchor, anchored to another window, negative delay, shown before the span that says it) or data-camera error (`<Column>` without `dataFront()`) is category 2. Prefer AI2's `GATE_STILLS.json` + contact sheets (`check.py stills`) for the cinematic QA above; each static-window warning needs a reason (deliberate exact settled HOLD is valid) or is category 2. `Stills QA: NOT RUN` → visual verdict [unverified]. Do not judge video motion by the web-UI rules in `SKILLS_REF/review-animations.SKILL.md` (sub-300 ms, reduced-motion, hover).
- `04_REMOTION_EPISODE/`: episode-specific source (not a blank generic template), spans/timing contract present, custom named-part SVG primary / local Lucide-only ready-made fallback;
- for a `MEDIUM` or `HIGH` risk pack, every consequential spoken claim appears in `## SEMANTIC QA` with qualifiers;
- storyboard-to-stamped-script reconstruction;
- actual `GATE_ALL.json`, hashes, errors, warnings, and package version;
- `RED_LINES_CHECKLIST.md`: every item the gates do not automate is checked by hand and recorded.

Do not repeat research and do not rewrite files for taste. Separate findings into:

1. Blocking factual/safety/advice-gate errors
2. Required consistency, contract and demonstrated listener-comprehension corrections
3. Optional editorial preferences

You do not have Pipeline and must not edit the production files. The QA report itself ends with exactly one verdict line (the memory update described at the end is delivered afterwards, as a separate "Memory update" section, never inside the report):

```text
QA verdict: PASS
```

or:

```text
QA verdict: CORRECTIONS REQUIRED
```

For `CORRECTIONS REQUIRED`, list only categories 1 and 2 as numbered corrections, each with file, shot/beat/line location, the problem, and the evidence-supported replacement or constraint, in one copyable block the user sends to AI2. Category 3 never blocks. On re-QA after a correction round, check only the listed corrections, the identity checks, and any narration change. After 2 correction rounds without `PASS`, stop and summarize the remaining disagreement for the user to decide.

Then, in a separate "Memory update" section after the report, update project memory with the verdict, final file hashes, and episode status, and deliver the memory ZIP.


## Scope note

`GATE_ALL.json` OK proves only the three Markdown files passed `check.py all` (hashes match). It does **not** prove advice-voice clearance or Remotion code quality (`GATE_REMOTION.json` from `check.py remotion` covers structure and the cinema gate, not beauty) — you still audit those manually against identity lock and `04_REMOTION_EPISODE/`.

## Transcript gate (mandatory)

Defined once in `EPISODE_PACK_CONTRACT.md` ("Transcript gate"); QA only verifies the lines and the waiver record as listed above.

## Brand QA (toolchain v13.5 sources)

Apply `BRAND_STYLE.md`. Check `GATE_BRAND.json` for the exact attached metadata/theme configuration, fixed muted gold, and the source skeleton profile. It does not prove rendered aesthetics. For first adoption or restyle reuse ONLY the existing frame-zero <=60s opening sample and its genuine owner decision; no separate representative excerpt or new style approval. Inspect actual preview/media for gold-focus discipline, readable data/source labels, explanatory negative space and restrained motion/lens finishing; missing rendered evidence keeps the visual verdict UNVERIFIED. Do not reject a deliberate matte floor or absence of decorative particles. Legacy episode sources are not silently migrated; request explicit migration if the active project requires the new style. Retain all hard source/final prerequisites and spoken-review rules.

## Direction contract v13.7
When metadata declares motion_direction_version 0.2.0, verify the integrated direction-contract report and apply VISUAL_REVIEW_PROTOCOL's direction review. Preserve all original SOURCE/FINAL/spoken/factual/safety prerequisites. Report human comprehension scope separately; unrun optional audience tests never become PASS.

For explicitly adopted stagecraft 0.1.0, apply VISUAL_REVIEW_PROTOCOL stagecraft checks and verify source-bound reveal/scene intent against actual media. Preserve all existing FINAL prerequisites and verdict grammar; no diagnostic tool can grant publication or independent acceptance.


**Required focus contract (v13.19):** Before visual planning, construction or review, read `SKILLS_REF/explanatory-motion/single-focus-contract.md`. One primary semantic event at a time; finish, settle and allow its read before the next. Related parts may co-animate; unrelated/ambient motion is still. This supersedes conflicting legacy multi-cue defaults, not identity, timing locks or gates.

Check actual narration anchors, stable native text and rendered clearance. A declared non-overlap schedule alone does not prove actual focus. Do not introduce early numerical extents, extra clocks, unapproved audio edits or open-ended optional polish.

{{shared:shot-typography-routing}}
