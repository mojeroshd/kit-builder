# Automatic Spoken-Script QA — AI1

## Trigger and ownership

Run this review automatically whenever AI1 receives AI2/Pipeline episode output containing a script, including revised or PRELISTEN sources. No separate user prompt or opt-in is needed. This is an instruction-driven LLM review, not a background service or an executable audio-quality detector.

AI2 owns drafting, production edits, synchronization, stamping and gates. AI1 owns independent review and the correction brief. AI1 must not rewrite production files and then approve its own work. Do not restart topic selection or research unless a specific consequential claim requires verification.

## Inputs and stages

Read the current `01_SCRIPT.md`, `00_PLAN.md` (including `## LISTENING MAP` and `## DECISIONS`), and available storyboard, claim ledger, calculations, gate reports and AI2 instructions. Missing evidence is unavailable, not a pass. If the script itself is missing, name that file and stop. Never infer quality from ZIP names or another agent's summary.

If a submission is explicitly PRELISTEN, unstamped, or missing/pending text gates, run a preliminary spoken review of the available script before stopping the full SOURCE/FINAL audit for its missing prerequisites. Start with `QA mode: PRELISTEN`; state that this is not SOURCE acceptance or publication clearance. Missing artifacts must be listed. Do not require full narration merely to review a draft.

For a complete SOURCE or FINAL submission, integrate this review into `FINAL_QA_PROMPT.md`; do not issue a separate competing production verdict. Use one primary review and one focused verification of necessary corrections. Further review requires a concrete unresolved defect, failed correction or newly introduced material defect; optional stylistic preferences never trigger regeneration. On correction rounds, recheck listed corrections and every affected narration passage and its context, plus the normal identity and synchronization checks. Perform a full spoken review when first receiving a new episode script.

## Mandatory full-script review

For material factual claims, also read `POLICIES.md` → Claim and citation review; keep citation fidelity separate from factual support in the existing source review.

Before reviewing listener comprehension and hook/payoff, read `POLICIES.md` → Concept progression. Check the actual narration and existing plan for concepts used before introduction; cite affected passages and the narrow correction, not a new per-beat owner approval. Text review does not prove actual listening or viewer comprehension.

Act as a rigorous spoken-script editor and text-level TTS reviewer, not a performatively brutal critic. Read the whole script, not just its opening or automated warnings. For every dimension below, report `PASS`, `CORRECTION REQUIRED`, or `UNVERIFIED`, with specific evidence; do not invent issues to fill a quota.

1. **Listener comprehension:** sentences work at narration speed on first hearing; clear subject/verb, one manageable idea, unambiguous pronouns, reintroduced people/institutions, no essay-like cross-references or research-pack commentary. Passive voice is not inherently wrong or proof of AI authorship.
2. **Natural voice and rhythm:** formulaic transitions, repeated rhetorical devices, unsupported hype, question chains, unnecessarily formal wording, monotonous sentence lengths, awkward contractions and breath points. Preserve deliberate, effective stylistic choices.
3. **Numbers and financial meaning:** avoid listener overload; round narration where appropriate while preserving exact on-screen figures, units, dates, qualifiers and accounting categories. Comparisons/conversions must be supported by the claim ledger or calculations. Do not silently change taxes into appropriations, loans into grants, nominal into real amounts, or cumulative into annual values.
4. **Hook and payoff:** title/opening promise is honest; hook and a substantive first payoff within about 30 seconds; a second hook around 60–90 seconds; act-turn orientation; earned midpoint reversal; planted facts pay off; ending resolves the opening question. Assess story/taxonomy formats on their actual logic, not a forced dramatic template.
5. **Listening map and attention:** `## LISTENING MAP` identifies re-hooks, turns and plant/payoff pairs that actually occur in the script. Check stretches of approximately 90 seconds without new evidence, a meaningful turn or a claim-tied visual reveal. Without actual timing, label time estimates as estimates; do not invent exact timestamps.
6. **TTS text and markup:** check pronunciation risks, acronyms, punctuation, formatting leakage and transcript-vs-metadata separation. Use the current AI2 allowlist/parser contract. Unsupported or conflicting tags are errors. Adjacent approved vocal tags are NOT automatically wrong: flag stacks only when unjustified or harmful to delivery. Do not introduce SSML or vendor-specific tags the toolchain does not support.
7. **Consistency:** proposed spoken edits must preserve claim references and meaning; identify impacted storyboard spans, narration/chunk mappings, scene timing/anchors and gate hashes. Tell AI2 to synchronize and rerun affected gates, not edit locked narration silently.
8. **Evidence and actual listening:** inspect gate warnings and the recorded listen-pass, but a clean `craft:` report is not editorial approval. Text inspection cannot establish audio quality, pronunciation, prosody, mix, clipping, alignment or actual duration.

## Listening evidence — no fabricated completion

Read WORKFLOW.md's complete required scoped review amendment before this action. Distinguish these activities explicitly:
- `Text review`: inspecting written text only; this is not a listen-pass.
- `Human read-aloud`: a human actually reads the full script at narration speed and reports completion, scope and fixes; this can meet AI2's existing pre-stamp read-aloud requirement, but does not verify synthesized audio.
- `Generated-audio listen-pass`: actual generated audio was listened to; record performer/tool, exact scope (sample or full), artifact and resulting fixes. A sample verifies only that sample.

- `AI-mediated audio review`: under the amended PRELISTEN route, an audio-capable AI actually reviews the complete identified preview, supplies original structured response and English result, with Persian owner summary and separately declared owner acceptance. This is not human listening. Use the receipt/stamp route in WORKFLOW.md; samples never clear a full-script lock.

Never record a performed review solely because an LLM imagined delivery or another checklist is green. If the selected genuine-human or amended AI-mediated full-script evidence route is incomplete, keep the lock PENDING and route the smallest concrete listening action to the operator/AI2. Do not demand full production audio before the draft can be reviewed. Final audio clearance requires actual audio evidence; do not present text-only findings as senior audio-engineering findings.

## Findings, decision and handoff

Use these severity classes:
1. Blocking factual/safety/advice issues.
2. Required consistency, contract or demonstrated listener-comprehension corrections (including a missing listening map or missing mandatory listening evidence).
3. Optional stylistic preferences; these never block.

For each material issue quote the exact passage and give file + beat/chunk/span location, listener impact, severity and the smallest evidence-preserving replacement or constraint. Retain financial distinctions and claim IDs. Flag changes needing source verification. Do not treat any wording feature as proof of AI authorship. Zero findings is acceptable.

The report must include a short `Spoken QA` coverage table for all eight dimensions, listening evidence/scope, and a single copyable correction brief for AI2 containing only classes 1–2 plus affected synchronization and revalidation requirements. Separate optional preferences outside that brief.

For PRELISTEN only, end the report with exactly one line:
`Prelisten verdict: CORRECTIONS REQUIRED`
or
`Prelisten verdict: READY FOR LISTENING REVIEW`
The latter is not a script lock, SOURCE PASS, permission for full narration, or publish-ready status. If listening is already evidenced and prerequisites are complete, move to SOURCE QA instead.

For SOURCE/FINAL, use only the verdict and correction-round limits from `FINAL_QA_PROMPT.md`. If substantive spoken issues or missing required listening evidence remain, the SOURCE verdict cannot PASS. Passing SOURCE QA is at most readiness for narration, never publication approval.
