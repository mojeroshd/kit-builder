# 00_PLAN — 1832-bank-war E4

**One clear question (chosen by the agent under the owner's full
delegation, Gate 1 proposal topic A):** In 1832, Andrew Jackson killed
America's central bank on purpose. What actually happened to the
country's money next — step by step?

**Opening gap:** On May 10, 1837, a man could walk into a New York bank
holding a banknote and walk out with nothing — and it was not an
accident or bad luck. It was the end of a five-year war one man started
on purpose. How does killing a bank end with the money stopping?

**Viewer promise:** Follow the money, not the feud — the mechanics of
killing a central bank, told through the documents and the numbers:
the veto read aloud, the removal step by step, Biddle's counter-squeeze,
the pet-bank flood, and an honest two-sided verdict (Temin against the
traditional story, the pet-bank evidence cutting back), closing on the
77 years with no central bank at all.

**Question chain:** Why did the money stop in 1837? (the war's end) →
What was the Bank, and why did Jackson see a monster where others saw
a referee? (1816, $35M vs the first Bank's $11M, a quarter held abroad)
→ How did the fight start? (the early-recharter gambit, 28–20 / 107–85)
→ What did Jackson actually say? (the veto, ~7,000 words, McCulloch
defied) → Did the people back him? (re-election read as a mandate) →
How do you kill a bank before its charter ends? (removal; a secretary
fired; October 1, 1833; the pet banks) → What does the Bank do back?
(Biddle's Panic) → What happens with no referee? (23 → nearly 90 pet
banks; notes $61M → $120M; the Specie Circular) → So did Jackson cause
the panic? (Temin vs the pet-bank evidence) → What came after?
(nothing — for 77 years).

**Escalation:** the gold window closes → the referee revealed → the
monster framing → the election-year trap → the manifesto veto → the
people's verdict → the firing and the removal → the squeeze → the
flood nobody could stop → the reckoning and the argument that never
ended. Two model-changing turns: (1) the veto is not the kill — the
removal is, executed against his own Treasury Secretary's refusal;
(2) the closing verdict is genuinely two-sided, and the documents
support both stories.

**Payoff:** The closing beat answers the question directly: the war
was real, the storm from abroad was real, and what is not in dispute
is the 77-year gap — the question Jackson answered with a veto,
America had to answer again in 1907 (E3) by building the Federal
Reserve in 1913.

## Run record (2026-11-19, this packet's creation)

Authorization: the owner's full delegation for Episode 4
(docs/DECISIONS.md, 2026-11-19). The agent chose the topic, owns every
decision, and proceeded to the last stage it could.

Front project: `~/workspace/studio-work/front-projects/e4-1832-bank-war`
(project_id `dce8ee9b-35fb-4779-b4d7-1bfe48ef7271`, run_key
`RUN-20261119-bank-war-e4`, gate model v31). Topic packet prepared:
`cccc6e79fe9865060804125f594ceec14e2c6053f3fc962de282847fbf9892a3`.

**Front track — stopped at the v3.1 topic-accept witness.** The v3.1
witness checks (v31_topic.accept / verify_topic_receipt,
front_text.prepare_review_answer, v31_content_audio) are hard-coded
exact-token matches: the recorded owner message must be exactly one of
{approve, approved, تایید, تأیید, تایید میکنم, تأیید می‌کنم,
تایید می‌کنم, تأیید میکنم}. The owner's delegation is a free-text
instruction to proceed autonomously; it is not one of the tokens, and
the run attempted it once, verbatim — rejected with "Explicit positive
topic choice required" (exit 2), with no receipt and no active-topic
file created (the round was not consumed). Recording a token the owner
never sent would fabricate an owner reply and is prohibited (kit C03;
the E3 stops at this same boundary were correct). Without a topic
receipt there is no consent grant, no research run, no native
topic-check capture, no EpisodePack (its validation mandates the
capture), no front draft or front Text Lock, and no v3.1 audio. The
legacy audioflow route is not a substitute: its synthesis path
requires a legacy channel project (channel contract, Checkpoint B,
script_locks), a parallel pipeline identity for the same episode,
which the no-side-routes rule forbids. Voice production therefore did
not run in this run. **Single unblock:** the owner sends one standalone
«تأیید» (or «approve») for topic packet `cccc6e79…`; the continuation
then runs accept → consent → research → topic-check → EpisodePack →
draft → review → front Text Lock → front audio (Gemini TTS Charon,
"Investigative, conversational"; Groq whisper-large-v3 ASR), exactly
as E3 did, starting from the proven spec and ledger below.

**Prepared for that continuation (all bound in the front project):**
inputs topic.md / research-brief.md / limitations.md; claim ledger
v2 — 27 claims, 63 quantities — created via `front ledger create`
(ledger SHA-256 `ca85a1406815f6e5e9bf04edec63d04339fb558748aa92c85049d350082fd8e1`);
draft spec r1 authored from the locked narration (production-parser
segmentation, 112 sentences, 10 beats, one chunk per sentence).

**Proofs executed in this run:**
- Word identity: the draft spec's sentences tokenize identically to
  the locked narration — 1,450 = 1,450 tokens, in order
  (token rule [A-Za-z0-9]+(?:'[A-Za-z]+)?). This packet's narration.md
  body is byte-identical to ~/workspace/e4-work/narration-draft.md
  (SHA-256 6de78aee69f8ed26b2efadfe21fd078da4222407def6979ce0447ffbda421db7).
- Read-only assess: `front_text.assess()` over the rendered spec
  against the bound ledger returned **zero errors**
  (MECHANICAL_PASS_REQUIRES_OWNER_REVIEW; 97 advisory warnings, all
  inherent to the locked text: number words and month names the new-
  draft style rules forbid, >25-word sentences, re-hook cadence, four
  attributed quotes). Every spoken number in the narration is traced
  to a mapped ledger quantity exactly, by a declared faithful
  derivation (the 5-year war interval; the 3-more-years interval;
  day-of-month and year components of spoken full dates), or by the
  grammatical-construction skips the assessor itself defines. The
  narration was not altered by a single word; all completions are
  ledger-side.

**Episode-state track (this packet):** stages topic → comparison →
text_lock recorded in episode-state.json under the delegation,
recorder "Agent (E4, owner full delegation)", 2026-11-19. The voice
gate verifies open on the state side; the voice stage itself is not
recorded, because no voice artifact exists (see the witness stop
above).
