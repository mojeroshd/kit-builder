# E14 — Fresh-eyes factual viewer pass (Gate 4, first run of the step)

Reviewer: an agent that did not build this episode. Inputs received: the
finished sample + the intent records only (locked narration, claim ledger,
banned list B1–B9, sealed shotlist, series catalogue). Facts only — no
aesthetics, pacing or style judgements.

- Sample: `runtime/e14/samples/e14-samples.mp4`, sha256
  `a760c350bdcb32ad7cb3200d73ae0a05c00bb9f0aa79fe2c626ea6bd2aad50bb`,
  60.067 s, 960×540, 30 fps.
- Packet: branch `episode/e14` @ `15aff54`.
- Catalogue: `docs/series-catalogue.json` on kit main (updated 2026-12-04).

## Excerpt map (built from the sealed shotlist)

| File time | Episode time | Shots present |
|---|---|---|
| 0–20.000 | 0–20.000 | E14_01 KineticStatement (0–7.420, photo-cleveland) · E14_02 NumberCard (7.420–16.480, doc-ar1895-contract) · E14_03 KineticStatement (16.480–23.440, photo-double-eagle; window cuts it at ep 20.0, mid-sentence) |
| 20.033–40.100 | 315.112–335.178 | E14_43 KineticStatement (315.109–319.489, photo-country-bank) · E14_44 KineticStatement (319.489–330.849, photo-teller) · E14_45 KineticStatement (330.849–335.169, photo-nyse; window ends 0.009 s into E14_46) |
| 40.100–60.067 | 631.545–651.545 | E14_74 KineticStatement (630.101–634.721, photo-greenback-2; window opens 1.444 s into the shot) · E14_75 PhotoCard (634.721–645.050, photo-cash-room) · E14_76 EndCard (645.050–651.550) |

Method: 29 frames extracted across the three windows and read; every
on-screen statement, card and credit in the windows was compared word-for-word
with the locked narration / shotlist spec; the sample's audio was transcribed
independently (Groq Whisper, per window) and its figures/dates compared with
the locked text and the claim ledger.

## Mismatches

**None.** Every class below was checked and is clean.

- **Numerals — clean.** On screen: NumberCard "$62,315,400 / IN BONDS, SOLD
  TO THE SYNDICATE" (file 8.6–16.2, ep 8.6–16.2) = claim C11 (bonds issued
  $62,315,400). "3,500,000 ounces" (file 19.8, ep 19.8) = C11 (3,500,000 oz).
  Spoken (ASR, window A): "$62,315,400" and "3.5 million ounces" — same
  values. The AR 1895 page used as texture behind the NumberCard carries its
  own printed figures (e.g. metallic-stock totals, "$14,256,694.80"); per the
  shot's recorded band note no printed line of it is spoken or claimed, none
  of it states a banned value, and none of it is a reserve figure — cleared
  as document content, not episode claims.
- **Dates — clean.** "February 8, 1895" (statement, file 5.0/7.0; spoken,
  ASR window A) = C11 contract date. "In the first days of May 1893, the
  stock market broke" (file 38.0/39.9) is consistent with C08 (crash May 5,
  1893) and makes no day claim. "THE PANIC OF 1893" (PhotoCard subline,
  file 46.0–53.3) and the spoken "In 1893, America watched the number fall"
  (ASR window C) match the episode's subject and the locked text.
- **Names — clean.** Credits read on screen match the shotlist credits
  exactly (Grover Cleveland · Library of Congress; U.S. Treasury Annual
  Report 1895; A Twenty-Dollar Gold Piece · National Numismatic Collection;
  A Bank Interior · Detroit Publishing Co.; At the Bank Counter · c.1893;
  New York Stock Exchange · c.1893; United States Note (National Numismatic
  Collection); U.S. Treasury Cash Room). No person is named on screen or in
  the window narration beyond the locked text (Treasury, syndicate,
  Washington as metonym — all as locked).
- **Quotes — clean.** No verbatim historical quotation appears in the
  windows (the one locked quote, Cleveland's "regarded as adequate"
  sentence, sits in the Rules section, outside all three windows). Every
  KineticStatement text rendered in the windows is word-for-word identical
  to the locked narration: E14_01 (file 7.0), E14_03 (file 19.8, as far as
  the window reaches), E14_43 (file 22.0), E14_44 (file 33.0/35.5, full
  sentence incl. "is my money still there?"), E14_45 (file 39.9), E14_74
  (file 41.0/43.0, both groups). ASR of all three windows reproduces the
  locked text with no figure or date deviation.
- **EndCard — clean.** Rendered (file 55.0–59.9): "NEXT / THE BANK HOLIDAY /
  The week America closed every bank." The title equals the queue head's
  `card_title` ("THE BANK HOLIDAY", topic "The Bank Holiday, 1933") in
  `docs/series-catalogue.json`, and the topic appears nowhere in the
  catalogue's published list (E1–E13, ending at Executive Order 6102, 1933).
  It does not repeat the E11/E14-original defect (Panic of 1907 is published
  #3 and is not named).
- **Banned-claims scan (B1–B9) — clean.** Pattern scan over all on-screen
  text fields of the full shotlist plus the window narration (locked text
  and ASR): no hits for B1–B9 or near-variants (no "500 banks failed" as a
  claim, no 25% unemployment, no $65M reserve, no $4.34M/112¼ profit, no
  Dow percentage, no Resumption-Act requirement, no "Morgan rescued/saved",
  no Europe-shipment figure, no single-cause Sherman statement). The single
  B1-shaped string in the episode (E14_50, outside the windows) is the
  locked narration's explicit refutation — "Most tellings of this story
  will tell you that 500 banks failed. The record does not say that." —
  which is the ledger's own corrected framing (C19), not a violation.

## Observations (not factual mismatches)

1. E14_02's spec carries a kicker, "THE CONTRACT · FEBRUARY 8, 1895", that
   does not appear in any of the nine frames sampled across the shot
   (file 7.6, 8.0, 8.6, 9.5, 10.5, 12.0, 14.0, 15.5, 16.2). The kicker's
   content is itself correct (C11); nothing false is stated — recorded as a
   spec-vs-render observation for triage, not a factual mismatch.
2. Coverage note: window C's audio opens 1.444 s into E14_74's cue, so the
   spoken head of "But begin where the paper begins" precedes the window;
   ASR recovers the window's speech from "A reserve is a promise…" onward,
   verbatim. The full sentence is on screen (file 41.0/43.0) and correct.

## Verdict

The sample's factual layer — every numeral, date, name, statement and the
closing card's promise — agrees with the claim ledger, the locked text and
the series catalogue. Zero factual mismatches.
