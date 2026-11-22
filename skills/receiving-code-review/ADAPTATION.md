# Adaptation record

- Skill: `receiving-code-review`
- Adapted: 2026-11-22
- Upstream: obra, `obra/superpowers` (MIT) —
  https://github.com/obra/superpowers/blob/main/skills/receiving-code-review/SKILL.md
  (raw text as fetched at `~/workspace/studio-work/runtime/skills-build-20261122/upstream/obra-receiving-code-review.md`)
- Selection record: report F #4 (`~/workspace/studio-work/runtime/repo-review/report-f-two-repo-skills-survey.md`) — ADAPT (light).
- Adaptation type: **light**, per report F #4.

## Kept from upstream (verbatim in substance)

- The Response Pattern: READ → UNDERSTAND → VERIFY → EVALUATE → RESPOND → IMPLEMENT
- The unclear-feedback rule: any unclear item stops everything until clarified, with
  upstream's 1–6 example kept in substance
- The external-reviewer checklist (technically correct here? breaks existing
  functionality? reason for the current implementation? reviewer has full context?)
- The conflict rule: a suggestion that conflicts with the human partner's prior
  decisions stops the work and goes back to the partner first
- The YAGNI check for "professional" features (grep for actual usage first)
- The implementation order (blocking → simple → complex; one at a time, test each)
- The pushback conditions and the factual, unadorned correction of a wrong pushback
- The common-mistakes table, minus the style rows listed under "Changed"

## Changed (the complete list)

1. **Sources rewired to ours.** Upstream's two sources (human partner / external
   reviewers) become five named sources: **the owner**, the **three cold-review
   routes** — (1) Gemini web (sound + vision), (2) ChatGPT web (visual second
   opinion), (3) the Gemini API defect pass (`scripts/gemini_qc.py`, budget-capped) —
   **Duck consults**, and **subagent reports**. Each gets its own handling block.
2. **Settled owner decisions outrank reviewer suggestions — always**, stated as the
   skill's second core rule and given its own stop-and-surface section. Upstream had
   the conflict as one pushback bullet and one checklist branch; here it is a hard
   stop with a named procedure (suggestion + decision + cost of each, owner's ruling
   required).
3. **Evidence standard made explicit.** Upstream's "verify against codebase reality"
   is written out as a three-outcome adjudication table (accepted / rejected as
   false / rejected as outranked), each requiring named evidence — for video
   findings, **frame proof** from the delivered file. A finding is never waved away
   by argument, plausibility, or a reviewer's known limits alone. This targets our
   recorded failure mode of findings adjudicated away without frame proof.
4. **Known reviewer limits written in.** Web reviewers sample ~1 frame/second, so
   motion findings are frame-verified before acceptance and **the owner's eyes
   govern motion**; **ChatGPT cannot judge sound subjectively**, so its audio
   remarks are never a mix verdict; the API defect pass judges only what its fixed
   prompt asks. Upstream has no reviewer-limit model.
5. **GitHub-thread mechanics dropped.** Upstream's closing section (reply in the PR
   comment thread via `gh api .../replies`, not as a top-level PR comment) is
   removed entirely — our verdicts do not arrive as GitHub review threads.
6. **No-gratitude / forbidden-responses style rules dropped.** Upstream's ban on
   gratitude expressions ("You're absolutely right!", "Great point!", any
   "Thanks…"), its acknowledgment examples built on that ban, and the matching
   common-mistakes row are removed, per report F #4: owner-facing language follows
   the owner's own rules (Persian, simple, short, direct), and finding reports
   follow `ponytail-review` / the cold-review triage format. A short
   "Owner-Facing Language" section states this instead of upstream's style rules.
   The substance underneath one forbidden response — never say "let me implement
   that now" before verification — is kept as discipline in the Response Pattern
   and Common Mistakes, without the wording policing.
7. **"Your human partner" renamed to the owner** throughout, and upstream's quoted
   partner rules ("External feedback — be skeptical, but check carefully"; "You and
   reviewer both report to me…") are folded into the owner / YAGNI sections in our
   terms rather than quoted.
8. **Verification checklist added** in house format, covering the evidence,
   frame-verification, reviewer-limit, and conflict-stop rules above.

Nothing else was changed.
