# Misreading tests — 0.2.0

## Before rendering
For consequential windows record expected_takeaway, plausible wrong_inference and not_proven. Phrase them from the locked packet, not the animator's preferred story. AI1 reviews these as hypotheses, not observed audience results.

## Controlled A/B
Keep narration, claims, qualifiers, span IDs, values, units and sources identical. Store a canonical locked_payload_sha256 in both variants. Change exactly one decision per comparison, named in changed_decision (e.g. boundary, connector direction, identity cue or cue timing). A hash supplied by AI2 is not proof the actual clips follow the payload: AI1 verifies source/media. A materially new style still needs user approval.

Use tools/prepare_comprehension_test.py to produce a local kit. Viewer files contain neutral questions and neutral clip codes, not the expected answer or design hypotheses. The reviewer key stays separate. Collect pseudonymous participant codes only; never invent responses or label AI-generated guesses as human evidence. No network submission or background survey is created.

## Ask without coaching
1. What changed?
2. How were the visible elements related?
3. What does this clip NOT establish?
Ask open answers before explaining labels or showing narration. An optional later audio-on pass must be stored as a separate condition; do not pool it with silent results. Counterbalance A/B order when comparing viewers, record viewing size/context and avoid revealing descriptive filenames.

## Evaluate cautiously
Keep raw responses, clip hashes, order/context, manual coding and reviewer rationale. Separate observed confusion, reviewer-predicted risk and taste. With few viewers report concrete answers/counts and limitations, not a universal comprehension score or claimed statistical significance. 'NOT_RUN' is honest; it never becomes PASS. Human testing is optional unless explicitly required for a project; missing it keeps audience comprehension UNVERIFIED, not automatically a factual/source gate failure. A demonstrated consequential misreading goes to AI1 category 2 for repair/retest.

## Reusable learning card
Append a decision record with relation/verb, context, exact version/clip hashes, changed factor, evidence tier (preference/producer observation/independent review/human observation), raw-evidence references, failure mechanism, adopted constraint, and transfer limits. Promote a decision only within its evidenced scope. A sample preference is not a universal rule. Store in the project's existing decision log rather than rewriting historical evidence.

Use comprehension-pair.template.json to add comprehension_pairs[] to the actual motion plan only after variants exist. Replace null hashes with the real canonical locked payload hash; do not hash only the chosen labels or fabricate a shared value. The kit tool validates actual video geometry/duration/audio condition and file hashes, not whether media tells the same facts. Check clips/metadata contain no descriptive treatment labels that defeat blinding; neutral filenames alone are insufficient.

## Observation refinement — v13.16 (no new required schema)
Keep current prompts and raw-response records. Separate what was NOTICED, stated OUTCOME, understood RELATION, invented CAUSE/AGENT/IDENTITY/QUANTITY/PERMISSION/CERTAINTY and UNRESOLVED. These are optional manual coding labels, not formal enums/automatic scores. A valid outcome-only reading with unspecified mechanism is not a viewer error. Preserve verbatim answer, existing clip/study references, question order, coder rationale/disagreement and whether observation or reviewer prediction. Do not add duplicate participant/entity registries.
Open questions first; asking 'what caused B?' may itself imply a cause. Use neutral 'what, if anything, can you conclude about why it happened?' only after unprompted description. Record returning-viewer/topic familiarity, viewing scale/audio/replays and prior variants. Counterbalancing doesn't erase carryover; for first impressions use independent viewer groups when feasible or disclose contamination. 'Cannot tell' is legitimate when mechanism is unknown. Optional delayed recall is a distinct actual task/condition, never inferred from immediate description. No population rates or fixed participant thresholds from formative observations. See research-adoption-v1316.md for methodology/transfer limits.
