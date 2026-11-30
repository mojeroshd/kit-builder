# D15 waiver — council (shora) decision record, E11 scene_sample

Date: 2026-11-29. Question: E11's measured text-page flat backing
is 66.036% of runtime against D15's 40% cap. Option A: register an
episode-scoped, expiring waiver. Option B: redesign ~156 s of shots
to get under the cap. Prompt and verbatim replies are held in the
episode runtime directory (runtime/e11/shora-d15/).

## Voices

- Xingchi Sol (GPT 6.1 Sol via Codex): A — grant the waiver,
  registered, episode-specific, expiring; keep D15 for other
  episodes.
- Gemini Neon (Deeper analysis): A — the rule is a proxy for viewer
  experience; the cold reviewers are the ground-truth test and did
  not find a slideshow; suggests a future D15 refinement for
  animated, evidence-bound crops.
- Duck (Claude Opus 5.5): A, with conditions — narrow scope tied to
  evidence-primary subjects, this episode named; record the 66%
  figure, the cold-review results and the binding-check pass as
  justification; flag D15 for revision; spot-check the longest run
  of flat backings.
- ML.ai Opus 5.5R: A, with conditions — episode-scoped, registered,
  expiring; cold-review evidence recorded as the justification; not
  generalised: any future waiver needs the same independent-viewer
  evidence, not just an author's argument. (ML.ai use disclosed to
  the owner; this chat cost 0.03 credits.)
- ML.ai GPT 6.1R Sol: B, after one audit — challenged the premise
  (the prompt called the backings "framed crops with camera
  movement" while D15 defines flat backing against subject
  treatment), argued a 66% vs 40% gap is not borderline, that
  cold viewers are weak judges of aggregate fatigue, and that most
  of the 156 s could be recovered by promoting backings to
  subject-treated shots. (ML.ai use disclosed; 0.02 credits.)
- Lumosel: unavailable (provider down since 2026-11-27).

## The audit Sol asked for (coordinator, local, verified)

The frozen classifier (tools/asset_mix.py) buckets by register,
exactly as D15's text defines it: a pool document under the DocPage
template is a subject treatment; the same document under any other
template is flat backing. Recomputed from the sealed shotlist and
pool, text_flat_pct is 66.036% — identical to the bound preflight
record. The classifier is not miscounting and there is no toolchain
defect: the 395 s genuinely are statement/card templates carried on
document pages. (The backings do render with the templates' camera
moves, but D15 measures register, not pixel motion; Sol's wording
point stands against the prompt, not against the measurement.)

On Sol's "promote the backings" route: converting statement shots
to DocPage treatments would remove the on-screen word-by-word
statement text — a settled channel ruling — for those lines, while
the same page fills the same screen; it changes the classifier's
register, not what the viewer's eye receives. That is the metric
trade in reverse, and it is rejected.

On "cold viewers are weak judges of fatigue": the stills rounds
were shot-by-shot over all 76 shots with a muted probe (18/18
match), and two independent video routes reviewed the samples;
neither produced an accepted monotony defect. The evidence is
stronger than a single sitting impression.

Spot-check (Duck's condition): the longest consecutive flat run is
96.5 s, E11_50–E11_59 — the Ledger accounting sequence.
Templates alternate inside it (number cards, statements, a line
chart) and every backing page differs; the stills rounds covered
each of those shots and the defects found there were fixed.

## Decision

Option A — the waiver is granted, 4 voices to 1, under the owner's
standing delegated approval (2026-11-23: where his opinion would
be asked, the council decides and its decision carries his advance
agreement). Registered as exceptions-register row W4: rule D15,
this episode's state record, scene_sample stage only, expires
2027-02-27. Conditions adopted: the justification above is the
record; the waiver does not generalise (a future waiver needs the
same independent-viewer evidence); D15's definition is flagged for
revision on the next version line — the library is frozen, so no
rule change is made now.
