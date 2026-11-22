---
name: writing-skills
description: Use when creating a new custom skill, editing an existing custom skill, or verifying a custom skill before it is relied on — including when a skill's wording, description, or guidance form is in question.
---

# Writing Skills

> Adapted 2026-11-22 from obra's `obra/superpowers` skill `writing-skills` (MIT) —
> https://github.com/obra/superpowers/blob/main/skills/writing-skills/SKILL.md
> The transferable core is upstream: match the form to the failure, trigger-only
> descriptions, and wording micro-tests. What changed is listed in `ADAPTATION.md`:
> the full pressure-scenario RED-GREEN-REFACTOR ceremony is dropped as a per-edit
> requirement, and the paths, types, and checklist are re-pointed at our custom-skills
> directory.

## Overview

A skill is a reference guide for a proven technique, pattern, or discipline — written
for a future agent who was not in the room when the lesson was learned. Skills are
reusable techniques, patterns, tools, and reference guides. Skills are **not**
narratives about how a problem was solved once.

**Core principle:** The wording of a skill is a claim about agent behaviour. Treat it
the way `tdd` treats a behavioural claim: check what agents actually do with the
wording before trusting it — but at the weight this shop can carry (see "Testing, at
our weight" below).

**This skill is the authoring standard the other skills in the 2026-11-22 batch were
built under** (`receiving-code-review`, `ponytail-review`, `ponytail`, and this one
itself): trigger-only descriptions, form matched to failure, and an `ADAPTATION.md`
beside every adapted skill. Where upstream talks about "skill TDD", this adapted
version is what that means here — the micro-tests and the one-baseline rule below,
not the full ceremony.

## Where Our Skills Live

Custom skills live in `~/workspace/custom-skills/<skill-name>/`:

```
<skill-name>/
  SKILL.md          # Main reference (required)
  ADAPTATION.md     # Required for adapted skills: upstream, Kept / Changed in full
  supporting files  # Only if needed: heavy reference (100+ lines) or reusable tools
```

- Flat namespace — all custom skills in the one directory, searchable by description.
- `name` uses only letters, numbers, hyphens, and **matches the folder name**.
- Keep principles, concepts, and short code patterns inline. Separate files only for
  heavy reference or reusable tools; invoke bundled scripts through their interpreter
  (`bash scripts/tool.sh`), never by bare path.

## The Description Is Trigger Conditions Only

A skill's `description` says **only when to use it**: triggering conditions and
symptoms, starting with "Use when…". It **never summarizes the skill's workflow**,
because an agent that reads a workflow summary follows the summary instead of
reading the skill.

- Write the description in third person, as conditions an agent can match against
  its situation ("Use when receiving review findings…", not "This skill helps you…").
- Include the searchable words an agent in the failure moment would use: the task
  names, the symptoms, the tools.
- If a sentence of the description would still make sense as an instruction for
  *how* to do the work, it does not belong in the description — move it into the body.

## Match the Form to the Failure

Before writing guidance, classify the baseline failure. The form that bulletproofs
one failure type measurably backfires on another.

| Baseline failure | Right form | Wrong form |
|---|---|---|
| Skips/violates a rule under pressure (knows better, does it anyway) | Prohibition + rationalization table + red flags | Soft guidance ("prefer...", "consider...") |
| Complies, but output has the wrong shape (bloated prompt, buried verdict, restated spec) | Positive recipe or contract: state what the output IS — its parts, in order | Prohibition list ("don't restate", "never narrate") |
| Omits a required element from something they already produce | Structural: REQUIRED field or slot in the template they fill in | Prose reminders near the template |
| Behavior should depend on a condition | Conditional keyed to an observable predicate ("if the brief exists, reference it") | Unconditional rule + exemption clauses |

**Why prohibitions backfire on shaping problems:** under a competing incentive
("make the prompt self-contained"), agents negotiate with "don't X". In head-to-head
wording tests on dispatch-prompt guidance, the prohibition arm produced clearly more
of the unwanted content than the recipe arm (fully separated distributions), and
trended worse than even the no-guidance control — micro-test your own case rather
than assuming, but never reach for the prohibition by default. A recipe leaves
nothing to negotiate: the output matches the stated shape or it doesn't.

**Rules for whichever form you pick:**

- **No nuance clauses.** "Don't X unless it matters" reopens the negotiation —
  appending a single nuance clause to a winning recipe degraded it from consistent
  to noisy in the same wording tests. Express a real exception as its own
  conditional on an observable predicate.
- **Exemption clauses don't scope.** "This limit doesn't apply to code blocks" still
  suppresses code blocks. If part of the output must be exempt, restructure so the
  rule can't reach it.

## Testing, at Our Weight

Upstream makes every skill and every edit pass a full pressure-scenario
RED-GREEN-REFACTOR cycle, enforced by an iron law with delete-the-skill threats.
**That ceremony is dropped here as a per-edit requirement** (see `ADAPTATION.md`):
it is the most expensive possible process for a one-agent shop, and its cost is why
skills would stop being edited at all. What replaces it:

### 1. One baseline scenario for discipline skills

For a **discipline-enforcing** skill (rules/requirements an agent must hold under
pressure — e.g. `tdd`, `verification-before-completion`,
`doubt-driven-development`), run **one** baseline scenario before writing: a
fresh-context subagent, given a task that tempts the failure, **without** the skill.
Record what it actually does and the rationalizations it uses, verbatim where they
matter. The skill is then written against those specific failures — not against
hypothetical ones — and the same scenario is re-run once with the skill present to
confirm the behaviour changed. One scenario, run twice. Technique, pattern, and
reference skills need application / recognition / retrieval scenarios instead, at
the same weight: one scenario that shows the skill is findable and usable.

### 2. Micro-test the wording

Full scenario runs are the final gate, but they are slow per iteration. Verify the
wording itself first with micro-tests:

1. **One fresh-context sample per call** — a single-shot subagent. System context =
   the realistic context the guidance will live in (the full skill or prompt
   template, not the guidance in isolation); the task = one that tempts the failure.
2. **Always include a no-guidance control.** If the control doesn't exhibit the
   failure, there is nothing to fix — stop, don't author the guidance.
3. **5+ reps per variant.** Single samples lie.
4. **Manually read every flagged match.** Score programmatically if you like, but
   template echoes and quoted counter-examples masquerade as hits; automated counts
   alone overstate both failure and success.
5. **Variance is a metric.** When guidance lands, reps converge on the same shape.
   Five different interpretations across five reps means the wording isn't binding —
   tighten the form before adding words.

Micro-tests verify wording; they do not replace the baseline scenario for discipline
skills.

### 3. Close the loopholes you actually saw

If testing surfaces a new rationalization, add its explicit counter and re-run the
affected check. Build the rationalization table and the red-flags list from the
iterations you actually ran — not from imagined ones.

## When to Create a Skill

**Create when:**

- The technique wasn't intuitively obvious — an agent had to learn it the hard way
- You'd reference this again across projects / episodes
- The pattern applies broadly (not project-specific)
- The failure it prevents has already happened, or demonstrably would

**Don't create for:**

- One-off solutions
- Standard practices well-documented elsewhere
- Project-specific conventions (those belong in the project's own docs / rules files)
- Mechanical constraints — if it's enforceable with a check, a validator, or a gate,
  automate it; save documentation for judgment calls. (Here: a rule that can live in
  `STAGE_RULES.md` as a `[machine]` check or in a Frozen Format validator does not
  become a skill.)

## Skill Types

- **Technique** — concrete method with steps to follow
- **Pattern** — a way of thinking about problems
- **Reference** — API docs, syntax guides, tool documentation
- **Discipline** — rules/requirements that must hold under pressure (tested per
  "Testing, at our weight" §1)

## Writing the Body

- **One excellent example beats many mediocre ones.** Complete, from a real
  scenario, showing the pattern clearly, ready to adapt. One language, not five.
- **No narrative storytelling.** "In session 2026-… we found…" is too specific to
  reuse; state the rule and the reason.
- **No generic labels** (helper1, step3) — labels carry semantic meaning.
- **Flowcharts only when a decision is genuinely non-obvious**, and never with code
  inside the nodes.
- **Keywords throughout** for search: errors, symptoms, tools, task names — a future
  agent finds this skill by matching its situation against the text.
- Every adapted skill ships an `ADAPTATION.md`: upstream named with its URL, what
  was **Kept**, and every change under **Changed** — completely, so the next agent
  never has to diff against upstream to learn what is ours.

## Common Rationalizations for Skipping Testing

| Excuse | Reality |
|---|---|
| "Skill is obviously clear" | Clear to you ≠ clear to other agents. Micro-test the wording. |
| "It's just a reference" | References can have gaps. One retrieval scenario shows whether it's findable. |
| "I'll test if problems emerge" | Problems = agents can't use the skill, discovered mid-task. Test before relying on it. |
| "I'm confident it's good" | Confidence is not a rep count. 5+ reps against a control is cheap; a bad skill is not. |
| "The full ceremony is too heavy, so no testing at all" | The ceremony was dropped, the testing wasn't. One baseline scenario + micro-tests is the floor, not the ceiling. |
| "Academic review is enough" | Reading ≠ using. Run the scenario. |

## Skill Creation Checklist

**Baseline (discipline skills):**

- [ ] One baseline scenario run WITHOUT the skill — behaviour and rationalizations recorded
- [ ] The skill addresses those specific failures, not hypothetical ones

**Authoring:**

- [ ] Folder name = frontmatter `name` (letters, numbers, hyphens only)
- [ ] YAML frontmatter has `name` and `description`; description starts with "Use when…" and states trigger conditions only — no workflow summary
- [ ] Guidance form matches the failure type (Match the Form to the Failure)
- [ ] For behaviour-shaping guidance: wording micro-tested against a no-guidance control (5+ reps, every flagged match read manually) — N/A for pure reference skills
- [ ] Clear overview with the core principle stated
- [ ] One excellent example, not several mediocre ones
- [ ] Adapted skill: `ADAPTATION.md` written, Kept / Changed complete

**Verification:**

- [ ] Baseline scenario re-run WITH the skill — behaviour changed as intended (discipline skills)
- [ ] New rationalizations from testing countered; rationalization table and red flags built from real iterations
- [ ] No narrative storytelling, no multi-language dilution, supporting files only for tools or heavy reference
- [ ] The file was read back after writing and the frontmatter parses as valid YAML

## Discovery Workflow

How a future agent finds a skill — optimize for this flow:

1. **Encounters the problem** ("this verdict conflicts with a ruling")
2. **Searches skills** (matches descriptions against its situation)
3. **Finds the skill** (the description's trigger conditions match)
4. **Scans the overview** (is this relevant?)
5. **Reads the patterns** (quick reference, tables)
6. **Loads the example** (only when implementing)

Put searchable terms early and often — and remember step 3 is why the description
carries triggers and nothing else.
