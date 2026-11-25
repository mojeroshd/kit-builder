# E9 full-fix1 — focused cold re-review triage (2026-11-25)

Route: **gemini-web** (mandatory route), new conversation, the standing cold
prompt verbatim, no complaint list. Conversation: "Documentary Sample
Critique and Analysis", gemini.google.com/app/7b63847cb737023a.

Artifact reviewed: `e9-fix1-rereview540.mp4` — a 104.4 s, 960×540 cut of
ONLY the windows changed by fix1, in timeline order, with ~1.5 s handles:
E9_05, E9_07, E9_14+E9_15, E9_23, E9_27, E9_31b, tail (E9_51/E9_52/E9_53).
sha256 `aee8d8b4f07c1e75ddeb1f16e019dba5f631ed6a75600da5aa5e83bfb9998a63`.
Source film: `e9-full-v2.mp4`, sha256
`ce8c0eba34ee5916c0e6715487fa47ef68236158007c78157d2784d5b91ad74b`.

## Verdict: NO new defects confirmed. The fix batch stands.

Item triage (reviewer timestamps are CUT time):

- **Mid-word cold open (00:00) / vault-door "flash" (00:52)** — artifacts of
  the coordinator's own cut handles (windows start/end ~1.5 s outside the
  changed shots). Not present in the film. REFUTED as film defects.
- **"He" unnamed at the Triffin book line (00:56)** — cut-context artifact;
  in the full film Triffin is named and introduced in the preceding shots.
- **Bundesbank flag "faint text/artifacting on blue fabric" (01:02–01:10)** —
  REFUTED by frame inspection (runtime/e9/full/rereview/verify/e927-307.png):
  the blue flag is the European Union flag; the "text" is its circle of gold
  stars. The German federal flag beside it is equally clean. No watermark,
  no artifact.
- **Audio "garble" at the Triffin attribution (01:01) and "stumble /
  'the set problem'" at the Camp David names (01:21–01:23)** — REFUTED by a
  fresh Groq ASR pass over the delivered v2 audio at 355–365 s, which reads
  clean: "…Paul Volcker, the Treasury's Undersecretary for Monetary Affairs,
  notably absent, the Secretary of State William Rogers and Henry…" The
  reviewer misheard "the Secretary of State" (same failure mode as the
  round-1 "statutory" mishear, refuted the same way). The voice master was
  full-ASR-verified at the voice seal with zero genuine deviations.
- **Text "clipped/cramped" at a reveal instant (00:10–00:12), voice/text
  "off-pace" (00:26–00:28)** — reveal-transient impressions at the
  reviewer's ~1 fps sampling; the shots' spot frames PASS and word_sync is
  444/444 on the final data. NOT SUSTAINED.
- **Everything else** (tables as visuals, word-by-word bars, quote-card
  design, names without photos, dense statement blocks, chart label
  brightness, Fort Knox brevity, Public Papers page behind the closing
  passage) — settled format and taste under standing owner rulings; the
  document/line mismatches that were defects are fixed and the reviewer
  raised no new mismatch.
- **Positively confirmed:** the ending now reads as designed — the closing
  passage over the Public Papers page of the address, "The window is still
  closed." over Fort Knox, then the silent NEXT card holding while the
  music fades. The reviewer calls the payoff "strong" and the teaser
  "clear" — defect 1's fix verified by a cold viewer.
