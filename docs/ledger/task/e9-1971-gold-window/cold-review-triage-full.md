# E9 full_render — cold-review triage of the delivered full film (2026-11-25)

Stage: full_render. Delivered file of record: `e9-full-v2.mp4`,
sha256 `ce8c0eba34ee5916c0e6715487fa47ef68236158007c78157d2784d5b91ad74b`
(571.133 s, 17,134 frames, 1920×1080). This file consolidates the
triage of every cold-review route that ran on the E9 full film. The
per-route working records stay where they were made (named per item);
nothing here edits them.

## Routes

- **gemini-web** (mandatory, sound + vision): round 1 on the v1 full
  film (`e9-full.mp4`, `f2d7d4a2…`) via its 540p review encode;
  focused re-review on the v2 changed-windows cut
  (`e9-fix1-rereview540.mp4`, `aee8d8b4…`; triage of record:
  `full-fix1-rereview-triage.md`).
- **chatgpt-web** (visual second opinion): round 1 on the v1 full
  film. The route itself declined all sound judgment (it inspected
  the audio only technically); its audio remarks carry no verdict
  weight.
- **gemini-aistudio** (Gemini 4 Neon): on the v1 full film; its nine
  checkable items are verdicted in `full-fix1-report.md` and
  summarised below.
- **gemini-api-incomplete**: the API QC route (`scripts/gemini_qc.py`)
  was retried at this stage and remains provider-down (HTTP 503 on
  every key, 0 requests consumed, budget 0 of 4 untouched). Route
  failure recorded, not silently skipped; retry stands for
  final_package.

## Gemini web, round 1 (v1 full film) — verdicts

Frame/data verification of every checkable claim:
`runtime/e9/full/cold-verify/VERIFY.md` (45 frames).

- **EndCard over the closing narration — ACCEPTED (defect).** The
  NEXT card first appeared at 552.167 s while narration ran to
  565.461 s: the last four sentences (13.29 s) played over the
  static card. Fixed in fix batch 1 (tail restructured: E9_51/E9_52
  narrated statements, E9_53 silent EndCard after the final spoken
  word) — `full-fix1-report.md`, defect 1.
- **E9_23 book title in lowercase — ACCEPTED (defect).** Screen
  printed "gold and the dollar crisis"; the locked narration prints
  "Gold and the Dollar Crisis". Fixed by pinning the statement text
  to the locked tokens; the batch's case-sensitive audit also found
  and fixed E9_31b — `full-fix1-report.md`, defect 2.
- **E9_14 document/line mismatch — ACCEPTED (defect).** Legible
  Proclamation 4074 (Aug 1971 surcharge) shown under the Nov 1961
  London Gold Pool line. The batch's sweep of every legible
  document/table/chart shot additionally confirmed the reviewer's
  ~00:34 allegation (E9_05, EO 11615 under the question passage)
  and found E9_15 (same class) itself; all three fixed with full
  identity audits — `full-fix1-report.md`, defect 3.
- **Reviewer's remaining alleged mismatches (~01:50 gold-flow
  table, ~03:34 ratio-over-table, ~05:02 country table) —
  REJECTED**, each with its frame/data reason in the sweep table in
  `full-fix1-report.md` (no 1949 line plays over E9_10; E9_18's
  table is 1945–70 and is the ratio's own denominator; E9_27's
  table is texture-class with a compatible subject family).
- **"$31.3B → $34.3B" and "$36 → $38" figure flips — REJECTED.**
  Designed counts passing through their intermediate values
  (E9_38 counts 0→34.3, E9_43 counts 0→38; both hold at the final
  value). Not defects.
- **"Statutory" garble in the narration — REJECTED.** The locked
  text is "the statute writes"; a fresh ASR pass over the delivered
  segment is word-for-word clean. Reviewer mishear.
- **Triffin quote "fades mid-sentence" — REJECTED.** The E9_24 card
  outlives its sentence by 0.60 s; the second sentence is carried
  by E9_25 on the same cue.
- **"11 years" counter mistimed — REJECTED.** The counter lags the
  voice by design measurement: it starts exactly at the spoken
  onset (295.30 s) and lands 0.96 s after the word ends — the
  opposite of the claim.
- **All remaining round-1 points — REJECTED** as settled format and
  taste under standing owner rulings (dense tables as texture with
  captions, document holds, chart proportions, "slide deck"
  impression, and the شورا-accepted E9_12 chart endpoints — the
  "by 1961" line is compatible with the ≈1959 crossing, not a
  clash). Noted, not a defect: E9_04's title plate leads its own
  text by ~0.3–0.5 s during its fade (template fade sequencing).

## ChatGPT web (v1 full film, visual only) — verdicts

- **E9_25 quote line "extremely dark, nearly disappears" at
  ~290 s — REJECTED.** Frame-measured on the v1 file (frames every
  0.2 s across the reveal, `runtime/e9/full/claim-e925/`): the line
  reaches full glyph brightness (235, identical to group 1) 0.33 s
  after onset and holds it for 3.2 s. The reviewer sampled
  mid-reveal (290.10 s, inside the reveal's first fifth). Full
  verdict: `full-fix1-report.md`.
- **The ending occupied by the EndCard — ACCEPTED** as the same
  defect already accepted from the Gemini web route above (its
  timing estimate was coarse); fixed in the same batch.
- **All remaining points — REJECTED** as the same settled
  format/taste class as the Gemini web round (dense tables, long
  document holds, caption-strip repetition, soft archival
  close-ups), with visibly loose timestamp mapping.

## Gemini AI Studio (Gemini 4 Neon, v1 full film) — verdicts

Full per-item verdicts with evidence: `full-fix1-report.md`
(AI Studio triage section, items 1–9; frames in
`runtime/e9/full/triage/`).

- Item 1, voice joins at 01:50 / 04:03 / 06:38 — **ACCEPTED as an
  observation, no action**: the flagged times are the TTS piece
  seams (within 0.7 s); per-piece loudness measured (spread 1.6 dB,
  steps at the flagged seams −0.8 / −0.3 / +1.2 dB). Coordinator's
  call: no voice change; no sealed text reopened.
- Item 2, Treasury photo reuse — **REJECTED**: two different
  photographs (source sha256 `a34a88f9…` vs `9646ccc4…`; average-hash
  Hamming distance 137/256).
- Item 3, E9_11 highlight over blank paper — **REJECTED as a new
  defect**: the band is the sealed, designed geometry bounding the
  whole table and is the subject of adjudication ADJ-E9-D11
  (frame-verified at scene stage). A tighter bottom edge is a v2.7
  candidate, not a fix made here.
- Item 4, E9_31b dangling comma — **ACCEPTED (defect), fixed**: the
  statement's closing punctuation came from ASR, not the locked
  text. The batch's same-class scan found exactly one more, E9_07,
  also fixed (final tokens pinned to the locked text).
- Item 5, E9_40 EO 11615 hold — **REJECTED as a mismatch**: the
  shot's first cues are the order's own subject; the later cues are
  the format's designed document hold; the shot is ADJ-E9-D40's.
- Item 6, E9_42 Federal Register page furniture — **REJECTED as an
  identity mismatch**: the page is the correct Aug 17, 1971 issue
  cover carrying the episode's own two instruments; the flagged
  lines are that issue's own table-of-contents furniture.
- Item 7, era fit (four sub-items) — **REJECTED**, none sustained:
  the U.S. Code page is the living statute the Echo section is
  about; the Washington aerial is dated 1911 in its own credit (the
  reviewer read 1931); the vault door is era-generic with no
  legible text; the two NumberCard backdrops are honestly credited
  antique photographs, subject-apt for their lines.
- Item 8, number formats (E9_19 / E9_29 / E9_46) — **REJECTED**:
  displays match the locked shot data exactly; the narration's
  spoken form is the same quantity in the card's compact unit
  style.
- Item 9, spelling — **REJECTED as an on-screen defect**: no
  on-screen "advisors" exists; screen texts match the sealed
  narration. One proofing note recorded for the v2.7 text_lock
  proofing pass ("defences" in the sealed prose); nothing changed.

## Gemini web, focused re-review (v2 changed windows) — verdict

**No new defects confirmed; the fix batch stands.** Triage of
record: `full-fix1-rereview-triage.md`. Every flagged item was
REJECTED with evidence (cut-handle artifacts of the coordinator's
own review cut; the "faint text" on the Bundesbank shot's blue flag
is the EU flag's circle of gold stars, frame-verified; the two
audio "garbles" refuted by a fresh ASR pass over the delivered v2
audio; reveal-transient impressions at the reviewer's ~1 fps
sampling against PASS spot frames and word_sync PASS on the
final data, 486 words in 19 words-mode shots). The ending was positively confirmed by the cold
viewer: closing passage over the Public Papers page, "The window
is still closed." over Fort Knox, then the silent NEXT card
holding while the music fades — defect 1's fix verified cold.

## Net result

Three defects ACCEPTED from the cold reviews (plus two same-class
findings the fix batch's own sweeps added: E9_15, and the E9_07 /
E9_31b final-token fidelity pair) — all fixed at the root in fix
batch 1 and verified on the delivered v2 file (final_gates PASS,
small_speaker PASS, spot frames PASS, focused cold re-review
clean). Every other finding is REJECTED above with its evidence.
The v2 file — not the reviewed v1 file — is the artifact this
stage seals; the changed windows are exactly the content the
focused re-review covered.
