> **LEGACY — historical Studio/production workflow.** Do not use its old commands as the active Phase 1 path; see the repository README.md. Preserved for reference.

## Brand and reference authority
Read `BRAND_STYLE.md`, `BRAND_DIRECTION.json` and `CHANNEL_CONCEPT_EN.txt` together with VISUAL_DIRECTION.md and SILENT_COMPREHENSION.md. BRAND_STYLE.md defines the modern, premium, minimalist dark-and-gold look; BRAND/STYLEBOARD.png illustrates still direction, not motion or factual proof. STYLE_REFERENCE remains **motion-craft-only-not-palette-or-permission**. Apply the brand to its craft, never inherit its colors, people or episode consent. Existing evidence, safety, timing and authorization gates retain priority; no extra render or approval is added.


# Silent comprehension — mandatory new-project direction (rc7)

## The owner's priority
A viewer who does NOT hear the narrator must still understand the core meaning, relationship and progression from the visual sequence. Animated decoration is insufficient. Full narration pasted on screen is not a substitute. Use short necessary names, dates, units and direct labels; the requirement is NOT a ban on all text, nor a promise that an isolated frame conveys the entire film. Narration can enrich nuance; it must not be the only carrier of the central mechanism or essential qualification. If a qualification changes the meaning, show it clearly too.

Read this together with VISUAL_DIRECTION.md and the actual supplied STYLE_REFERENCE. That study is a craft reference only; its historical style acceptance is NOT a new silent-comprehension certificate. Do not fabricate owner/cold-viewer feedback. Current faceless/history/source constraints remain.

## Translate the script before animating
For EACH existing narration beat/window, author the existing expected_inference as a plain silent takeaway. Then decide what visible before/action/after, relationship, comparison or resulting state lets a first-time viewer infer it without audio. Bind evidence to actual entity ids, not new parallel registries. Distinguish money, claim, equity, ownership and obligation; trace the same identifiable object, who gives/receives what and what remains. Use diagrams when a mechanism needs them, not a generic icon illustrating a noun. Predict the likely wrong inference before polishing: for example, does the viewer confuse a transfer with repayment, or a changed owner with new money to the issuer? Use the existing likely_misreading/disambiguation fields to identify the visible distinction, including meaningful states that remain unchanged. Do not satisfy this with a paragraph explaining the diagram. Labels may identify; they must not do all the explaining.

In CHANNEL_BRIEF.visuals add:
- silent_comprehension_policy = ledger.silent-comprehension.v1
- silent_story.silent_thesis: the episode's visible takeaway.
- silent_story.vocabulary: rows {concept, form, distinction}, for concepts actually used. Reuse an established meaning where appropriate; document deliberate variation. Meaning stays consistent while composition may vary. Do not impose a universal 'debt equals weight' metaphor or color-only coding.
New PROJECT init sets the same policy automatically. Put silent_comprehension_policy in actual host meta AND motion-plan, and copy the reviewed vocabulary to motion-plan.concept_vocabulary. Missing/mismatched flags or vocabulary block new adopted projects. Prior rc6/legacy projects are not silently restamped.

For each motion-plan window, add story_motion.silent_story:
```
{
  "claim": "EXACT existing expected_inference, not a new factual claim",
  "concepts": ["existing episode vocabulary concept"],
  "visible_evidence": [{"entity":"existing entity id", "change":"What visible change or resulting state supports the inference"}],
  "likely_misreading": "A plausible wrong takeaway",
  "disambiguation": "What the viewer can see that rules it out",
  "necessary_labels": ["short identifying label or essential unit"],
  "narration_only_details": ["Only nonessential enrichment, never the missing core mechanism"]
}
```
Lists may be empty where specified. The focal entity must carry visible explanatory evidence. These are PLANNING DECLARATIONS, never proof that the rendered scene actually communicates them. Existing story-motion action, finite adapter, SVG scanner, source quantities, units, settled reading, evidence and timing gates still apply. A payoff hold shows the resulting relationship; quiet images need not wiggle. No arbitrary motion-per-second quota.

## Related craft, selected for the claim
- Abstraction: deliberately move from a concrete document/transaction to a whole system, preserving identity and scale meaning.
- Magnitude: use source-grounded proportion, a clear denominator/unit and truthful comparison. Count-up speed must not invent a historical rate or process. Keep quantitative reading geometry stable.
- Evidence/uncertainty: distinguish documented, estimated and illustrative elements only when relevant; don't collide with existing instrument/category cues. Never invent archival documents or label illustrative motion as historical observation.
- Flows/networks: arrows have an explicit consistent meaning (money transfer, ownership change or obligation are different). Avoid hairballs and unwarranted causal implications.
- Orientation, direct labels and mobile legibility: make when/where/which entity apparent when needed, without a compulsory persistent footer. Preserve contrast and non-color cues.
- Motifs and callbacks: prepare and pay off a visible idea, not repeat wallpaper.
- Camera moves, simulations and complex maps are OPTIONAL and only allowed when the active implementation supports them and evidence warrants them. Do not weaken the finite profile or add a tool shopping list.

## Reuse current review, do NOT create more render rounds
1. Review the whole episode source/treatment once coherently. In the EXISTING hash-bound risky_visual_review receipt add silent_comprehension_review = {policy:"ledger.silent-comprehension.v1", mode:"source-prediction", window_ids:[ALL actual plan keys in order], notes:"Specific visual reasoning and potential misreading"}. This is prediction from source, NOT a claim of watching video.
2. Inspect the EXISTING one frame-zero <=60s opening sample with audio muted at normal speed and practical phone viewing size. Do not render a muted duplicate or caption-only replacement. Observe before comparing with script; then compare inference and qualifications with the locked intended claim. Ask 'What happened, who transferred/owes what, what changed, what remained?' not 'Did it look nice?'. Check the intermediate transfer and the state at the actual cut, not only a polished final frame. Treat an incorrect takeaway as a specific direction defect; repair its cause rather than adding effects or captions to hide it. Repair only a specific demonstrated problem, no automated retry or new sample ladder.
3. Attach actual observations to the EXISTING opening_sample_acceptance receipt. This uses the same genuine owner decision; do not ask for a second special approval or claim the owner performed a test they did not. The assistant may be the named observer of its own actual muted inspection. This is NOT an independent cold-viewer study.
4. After one gated native1080 complete candidate, the EXISTING actual independent full_candidate_av_review also records whole-candidate silent observations. Use that same file; cover all actual window keys. Real independent and owner exact-byte final acceptance are unchanged. No second encode for review/delivery.

Media receipt field:
```
"silent_comprehension_review": {
 "policy":"ledger.silent-comprehension.v1",
 "mode":"muted-playback-existing-file",
 "scope":"opening-sample OR whole-candidate (choose one)",
 "audio_disabled":true,
 "not_replaced_by_caption_reading":true,
 "observer_id":"actual observer identifier",
 "observer_kind":"assistant OR human-reviewer OR owner (choose one)",
 "observations":[{"window_id":"actual key", "observed_takeaway":"What the observer understood from images", "unresolved_confusions":[]}]
}
```
Whole-candidate observer must match the existing actual independent reviewer_id. Opening observations must exactly cover the checked_windows recorded in the actual immutable opening execution, NEVER future unrendered windows or the full episode. A cut-off window is reviewed only within its visible sample portion. This structural coverage check cannot determine what someone really watched or ensure every visible moment was understood. Report actual reviewed scope honestly. Unresolved confusion blocks acceptance; record the issue and stop for the real targeted decision, do not erase observations to manufacture PASS. If playback/inspection is unavailable, report NOT RUN and preserve the gate; don't invent observations from contact sheets, source or the benchmark. No fictitious human respondents or retention/analytics claims.

## Evaluation boundaries
Software checks declarations, ids, source-bound receipt scope and required observations, NOT semantic truth or human comprehension. A beautifully animated but confusing scene is a failure of direction even if all structural checks pass. Reading an entire narration as subtitles does not satisfy this criterion. Use genuine reviews of existing media to assess understanding. This maintenance creates no API/TTS/render/publication grant and no additional routine approval.
