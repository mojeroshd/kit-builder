---
name: doubt-driven-development
description: Subjects every non-trivial decision to a fresh-context adversarial review before it stands. Use when you want every assumption cross-examined before proceeding, when stress-testing a plan for hidden failure modes, when correctness matters more than speed, when working in unfamiliar code, when stakes are high (production auth, security-sensitive logic, a high-stakes migration, irreversible operations), or any time a confident output would be cheaper to verify now than to debug later.
---

# Doubt-Driven Development

> Adapted 2026-11-22 from Addy Osmani's `addyosmani/agent-skills` (MIT, Copyright (c) 2025
> Addy Osmani), commit `8c99fa36d90068c82d547f7c12a9d67a3e95f4ee` —
> https://github.com/addyosmani/agent-skills/blob/8c99fa36d90068c82d547f7c12a9d67a3e95f4ee/skills/doubt-driven-development/SKILL.md
> The cycle, the classification precedence and the stop rule are upstream, verbatim in
> substance. What changed is listed in `ADAPTATION.md`: the cross-model CLI machinery is
> replaced by our cold-review routes, and the reviewer wiring names our own channels.

## Overview

A confident answer is not a correct one. Long sessions accumulate context that quietly turns assumptions into "facts" without anyone noticing. Doubt-driven development is the discipline of materializing a fresh-context reviewer — biased to **disprove**, not approve — before any non-trivial output stands.

This is not `/review`. `/review` is a verdict on a finished artifact. This is an in-flight posture: non-trivial decisions get cross-examined while course-correction is still cheap.

## When to Use

A decision is **non-trivial** when at least one of these is true:

- It introduces or modifies branching logic
- It crosses a module or service boundary
- It asserts a property the type system or compiler cannot verify (thread safety, idempotence, ordering, invariants)
- Its correctness depends on context the future reader cannot see
- Its blast radius is irreversible (production deploy, data migration, public API change)

In this operation the definition also covers our stage artifacts, which are decisions with the same shape:

- A narration **text lock** (claims and numbers the whole episode is built on)
- A change to a **Frozen Format template, a gate, or a threshold**
- A **full-render go-ahead**, an upload, or anything else the autonomy rules reserve
- A method designed for a stage (the read-first rule: a new method replaces a recorded one only explicitly, with the reason recorded)

Apply the skill when:

- About to make an architectural decision under uncertainty
- About to commit non-trivial code
- About to claim a non-obvious fact ("this is safe", "this scales", "this matches the spec")
- Working in code you don't fully understand

**When NOT to use:**

- Mechanical operations (renaming, formatting, file moves)
- Following a clear, unambiguous user instruction
- Reading or summarizing existing code
- One-line changes with obvious correctness
- Pure tooling operations (running tests, listing files)
- The user has explicitly asked for speed over verification

If you doubt every keystroke, you ship nothing. The skill applies only to non-trivial decisions as defined above.

## Loading Constraints

This skill is designed for the **main-session orchestrator** (here: the main agent / coordinator), where Step 3 (DOUBT, detailed below) can spawn a fresh-context reviewer.

- **Do NOT add this skill to a subagent's brief as a step it runs on itself.** A worker that follows Step 3 would try to spawn its own reviewer — the orchestration anti-pattern forbidden by `references/orchestration-patterns.md` ("personas do not invoke other personas"). Doubt cycles are run by the coordinator, on artifacts the workers produce.
- **If you find yourself applying this skill from inside a subagent context** (where nested spawn is not available): the preferred path is to surface to the coordinator that doubt-driven cannot run nested and let the main session handle it. As a last resort only, a degraded self-questioning fallback exists — rewrite ARTIFACT + CONTRACT as a fresh self-prompt with a hard mental separator from your prior reasoning, and walk Steps 1–5. This is **not fresh-context review** (you carry your own context with you), so flag the result as degraded and prefer escalation whenever the coordinator is reachable.

## The Process

Copy this checklist when applying the skill:

```
Doubt cycle:
- [ ] Step 1: CLAIM — wrote the claim + why-it-matters
- [ ] Step 2: EXTRACT — isolated artifact + contract, stripped reasoning
- [ ] Step 3: DOUBT — invoked fresh-context reviewer with adversarial prompt
- [ ] Step 4: RECONCILE — classified every finding against the artifact text
- [ ] Step 5: STOP — met stop condition (trivial findings, 3 cycles, or user override)
```

### Step 1: CLAIM — Surface what stands

Name the decision in two or three lines:

```
CLAIM: "The new caching layer is thread-safe under the
        read-heavy workload described in the spec."
WHY THIS MATTERS: a race here corrupts user data and is
                  hard to detect in QA.
```

If you can't write the claim that compactly, you have a vibe, not a decision. Surface it before scrutinizing it.

### Step 2: EXTRACT — Smallest reviewable unit

A fresh-context reviewer needs the **artifact** and the **contract**, not the journey.

- Code: the diff or the function — not the whole file
- Decision: the proposal in 3–5 sentences plus the constraints it has to satisfy
- Assertion: the claim plus the evidence that supposedly supports it (kept distinct from the Step 1 CLAIM block, which is the orchestrator's hypothesis under scrutiny)

Strip your reasoning. If you hand over conclusions, you'll get back validation of your conclusions. The unit must be small enough that a reviewer can hold it in mind in one read — if it's a 500-line PR, decompose first.

Strip reasoning, not evidence: if a caller, guard or test contradicts the claim, include it in the unit.

### Step 3: DOUBT — Invoke the fresh-context reviewer

The reviewer's prompt **must be adversarial**. Framing decides the answer.

```
Adversarial review. Find what is wrong with this artifact.
Assume the author is overconfident. Look for:
- Unstated assumptions
- Edge cases not handled
- Hidden coupling or shared state
- Ways the contract could be violated
- Existing conventions this might break
- Failure modes under unexpected input

Do NOT validate. Do NOT summarize. Find issues, or state
explicitly that you cannot find any after thorough examination.

ARTIFACT: <paste artifact>
CONTRACT: <paste contract>
```

**Pass ARTIFACT + CONTRACT only. Do NOT pass the CLAIM.** Handing the reviewer your conclusion biases it toward agreement. The reviewer must independently determine whether the artifact satisfies the contract.

Here, the fresh-context reviewer is a **subagent spawned by the coordinator** with the adversarial prompt above pasted verbatim into its brief — a fresh subagent starts with isolated context by design, which is exactly what this step needs. The adversarial prompt takes precedence over any default response shape the reviewer would otherwise use (balanced verdicts with strengths and weaknesses); doubt-driven needs issues-only output. If a reviewer's response shape can't be overridden cleanly, use a generic subagent with the adversarial prompt.

For perceptual artifacts (a rendered video sample, a mix, a thumbnail), the reviewer is one of the cold-review routes in the cross-model section below — a fresh viewer who knows nothing about how the artifact was made. The standing cold-review prompt for video samples is the operation's fixed text; use it verbatim, with no complaint list attached.

#### Cross-model escalation — our cold-review routes

A single-model reviewer shares blind spots with the original author — a colder, different-architecture model catches them. Upstream, this step invoked Gemini/Codex CLIs with a per-run user confirmation. **Here the cross-model routes are standing infrastructure the owner set up and pre-authorized** (2026-11-21/22): cold review runs through them by default for stage artifacts, with no per-cycle question. The named channels:

1. **Gemini web** (gemini.google.com, via the saved Secure Vault login) — the sound + vision reviewer. It hears the mix as well as seeing the picture, so it is the primary channel for video samples.
2. **ChatGPT web** (chatgpt.com, via the saved Secure Vault login) — the visual second opinion. It cannot judge sound subjectively (technical inspection only); never treat its audio section as a mix verdict.
3. **Gemini API defect pass** (the kit's `scripts/gemini_qc.py`) — a fixed-prompt defect hunter (text clipping/overflow, highlight alignment, duplicates), inside its code-enforced request budget (4 per episode, hard cap 5). It does not judge sound, pacing, or overall impression.

Rules for every channel:

- Pass ARTIFACT + CONTRACT only. **No CLAIM, no session context, no complaint list** — a reviewer told what to find will find it, and the cold review's value is that it is cold.
- **Nothing else leaves.** No keys, tokens, account internals, or the user's private data ever go to an external reviewer (standing owner rule for external AIs). The artifact under review is the whole payload.
- **Channel limits are known and priced in.** The web reviewers sample roughly one frame per second: their motion-smoothness verdicts are unreliable and are **frame-verified against the delivered file before acceptance**; on motion questions the owner's eyes govern. A finding is data for Step 4, never a verdict by itself.
- **A failed channel is announced, never silently skipped.** If a route is down (login expired, provider 503, budget exhausted), say which channel did not run and why, in the cycle's output. Skipping is acceptable; silent skipping is not.
- In non-interactive contexts (scheduled runs, background work), the same routes run under the same standing authorization; a channel that cannot run is announced in the run's report exactly as above.

### Step 4: RECONCILE — Fold findings back

The reviewer's output is data, not verdict. **You are still the orchestrator.** Re-read the artifact text against each finding before classifying — rubber-stamping the reviewer is the same failure mode as ignoring it.

For each finding, classify in this **precedence order** (first matching class wins):

1. **Contract misread** — reviewer flagged something specifically because the CONTRACT you provided was unclear or incomplete. Fix the contract first, re-classify on the next cycle.
2. **Valid + actionable** — real issue requiring a change to the artifact. Change it, re-loop.
3. **Valid trade-off** — issue is real but cost of fixing exceeds cost of accepting. Document the trade-off explicitly so the user sees it.
4. **Noise** — reviewer flagged something that's actually correct under context the reviewer didn't have. Note it, move on, and ask: would adding that context to the contract have prevented the false flag?

A fresh reviewer can be wrong because it lacks context. Don't defer just because it's "fresh."

### Step 5: STOP — Bounded loop, not recursion

Stop when:

- Next iteration returns only trivial or already-considered findings, **or**
- 3 cycles completed (escalate to user, don't grind a fourth alone), **or**
- User explicitly says "ship it"

If after 3 cycles the reviewer still surfaces substantive issues, the artifact may not be ready. Surface this to the user — three unresolved cycles is information about the artifact, not a reason to keep looping.

If 3 cycles is "obviously insufficient" because the artifact is large: the artifact is too big — return to Step 2 and decompose. Do not lift the bound.

## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "I'm confident, skip the doubt step" | Confidence correlates poorly with correctness on novel problems. Moments of certainty are exactly when blind spots hide. |
| "Spawning a reviewer is expensive" | Debugging a wrong commit in production is more expensive. The check is bounded; the bug isn't. |
| "The reviewer will just nitpick" | Only if unscoped. Constrain the prompt to "issues that would make this fail under the contract." |
| "I'll do doubt at the end with `/review`" | `/review` is a final gate. Doubt-driven catches wrong directions early when course-correction is cheap. By PR time it's too late. |
| "If I doubt every step I'll never ship" | The skill applies to non-trivial decisions, not every keystroke. Re-read "When NOT to Use." |
| "Two opinions are always better than one" | Not when the second has less context and produces noise. Reconcile, don't defer. |
| "The reviewer disagreed so I was wrong" | The reviewer lacks your context — disagreement is information, not verdict. Re-read the artifact, classify, then decide. |
| "Cross-model is always better" | Cross-model catches blind spots a single model shares with itself, but each of our channels has known limits (about one frame per second of sampling; ChatGPT cannot judge sound). Frame-verify motion findings before accepting them, and let the owner's eyes govern motion. |
| "The routes are set up, so I can send anything out" | Only the artifact under review goes out — never the CLAIM, never session context, never keys, accounts, or internal state. The standing authorization covers the review, not the filing cabinet. |

## Red Flags

- Spawning a fresh-context reviewer for a one-line rename or formatting change
- Treating reviewer output as authoritative without re-reading the artifact text
- Looping >3 cycles without escalating to the user
- Prompting the reviewer with "is this good?" instead of "find issues"
- Skipping doubt under time pressure on a high-stakes decision
- Re-spawning fresh-context on an unchanged artifact (you'll get the same findings; you're stalling)
- **Doubt theater (checkable signal)**: across 2 or more cycles where the reviewer surfaced substantive findings, zero findings were classified as actionable. You are validating, not doubting. Stop and escalate.
- Doubting only after committing — that's `/review`, not doubt-driven development
- **Silently skipping a cold-review channel that was supposed to run.** Even when a channel is down, the skip must be visible in the cycle's output, with the reason.
- Falling back silently when a cold-review route errors or its login has expired — surface the failure and let the user redirect
- Stripping the contract from the reviewer's input
- Passing the CLAIM to the reviewer (biases toward agreement)

## Interaction with Other Skills

- **Two-stage review of delegated work** (our standing practice: spec compliance first, then quality): complementary. That review is a post-hoc verdict on a finished deliverable; doubt-driven is in-flight per-decision. Use both.
- **`tdd`** (installed custom skill): TDD's RED step is doubt made concrete — a failing test is a disproof attempt. When TDD applies, that failing test *is* the doubt step for behavioral claims.
- **`diagnosing_bugs`** (installed custom skill): when the reviewer surfaces a real failure mode, drop into the diagnosing-bugs skill to localize and fix — no fix before a deterministic red repro of the exact symptom exists.
- **Source vetting** (narration claims work): the claims process verifies *facts* against primary sources. Doubt-driven verifies *your reasoning about the artifact*. The claim ledger checks the number exists; doubt-driven checks you used it correctly under the contract.
- **Repo orchestration rules** (`references/orchestration-patterns.md`, bundled): this skill orchestrates from the main session. A persona calling another persona is anti-pattern B — see Loading Constraints above.

## Verification

After applying doubt-driven development:

- [ ] Every non-trivial decision (per the definition above) was named explicitly as a CLAIM before standing
- [ ] At least one fresh-context review per non-trivial artifact (a failing test produced by TDD's RED step satisfies this for behavioral claims, per Interaction with Other Skills)
- [ ] The reviewer received ARTIFACT + CONTRACT — NOT the CLAIM, NOT your reasoning
- [ ] The reviewer's prompt was adversarial ("find issues"), not validating ("is it good")
- [ ] Findings were classified against the artifact text (not rubber-stamped) using the precedence: contract misread / actionable / trade-off / noise
- [ ] A stop condition was met (trivial findings, 3 cycles, or user override)
- [ ] Every cold-review channel that ran is named in the output; any channel that failed or was skipped is announced with its reason
- [ ] External reviewers received ARTIFACT + CONTRACT only — no CLAIM, no session context, no keys, accounts, or internal state
- [ ] Motion findings from a web reviewer were frame-verified against the delivered file before being accepted
