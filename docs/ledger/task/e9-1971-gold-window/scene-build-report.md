# E9 scene build report — 1971, the night America closed the gold window

Date: 2026-11-24. Worktree `kit-wt-e9topic`, branch `task/e9-topic`.
Library: Frozen Format v2.4 (kit main `b3ab3b0`), FROZEN for the stability count.
Status: **SEAL BLOCKED — two frozen-library defects + one ready data fix.**
The scene-sample seal cannot run until the coordinator decides the library
question (see §6). Nothing in this report is a seal; the record
`scene-sample-record.json` in this packet is a DRAFT marked BLOCKED.

## 1. Hero chart data (prerequisite, DONE)

Transcribed from FRASER *Banking and Monetary Statistics 1941–1970*,
full PDF `BMS41-70_complete.pdf` (75 MB, `runtime/e9/fraser/`).
PDF page = printed page − 5 (approx). Numbers read from rendered page
images (pdftoppm); the text layer was cross-check only.

- **Gold stock** — Table 14.1, printed p. 899, end of December, $M:
  1949: 24,563 · 1950: 22,820 · 1951: 22,873 · 1952: 23,252 · 1953: 22,091 ·
  1954: 21,793 · 1955: 21,753 · 1956: 22,058 · 1957: 22,857 · 1958: 20,582 ·
  1959: 19,507 · 1960: 17,804 · 1961: 16,947 · 1962: 16,057 · 1963: 15,596 ·
  1964: 15,471 · 1965: 13,806 · 1966: 13,235 · 1967: 12,065 · 1968: 10,892 ·
  1969: 11,859 · 1970: 11,072.
- **Total claims** — Table 15.1, printed pp. 932–933, end of December, $M:
  1949: 6,937 · 1950: 8,892 · 1951: 8,849 · 1952: 10,431 · 1953: 11,357 ·
  1954: 12,454 · 1955: 13,524 · 1956: 15,291 · 1957: 15,825 · 1958: 16,845 ·
  1959: 19,428 · 1960: 21,027 · 1961: 22,936 · 1962: 24,268 · 1963: 26,394 ·
  1964: 29,364 · 1965: 29,569 · 1966: 31,020 · 1967: 35,667 · 1968: 38,473 ·
  1969: 45,914 · 1970: 46,960.
- Crossing between Dec 1959 and Dec 1960 — consistent with the locked
  narration's "by 1961".
- Files: `hero-chart-data.csv` + `hero-chart-data.md` in this packet.
- The chart asserts ONLY these transcribed values plus the Katz Aug 1971
  anchors (gold $10,229M; uncovered $34,289M; total $37,274M), labelled as
  the Federal Reserve's own closing count, never spliced into the annual
  line as a 1971 point.

## 2. Assets — 46 in the pool, 0 duplicates, 0 unused

18 photographs + 28 documents, all public-domain US federal works or
FRASER/govinfo publications, every `narration_line` set to its shot's
first sentence verbatim from the sealed `narration-map.csv`.
Pool builder: `runtime/e9/frozen/build/make_pool.py` →
`runtime/e9/frozen/pool.json` (sha
`4a9258820dab6e75a28d949b8e65cc6d5719d281e7d5f0f844feb8df3d420498`).

- Camp David: WHPO-7020 frame 17A group portrait, 650×450 contact-sheet
  crop (`camp-david-whpo.jpg`, E9_04 PhotoCard). **Owner ruling
  2026-11-24: the contact-sheet resolution is APPROVED AS-IS; no $20
  high-res scan will be ordered.** Presented as a PhotoCard (card size,
  not full-screen); the stills review finds it reads clearly at that
  size. No quality-floor blocker remains. Do not use any other meeting
  photo.
- Triffin portrait: NOT acquired. Wikimedia 429 (hard stop); OAC photo
  has no digital file; Tooze blog photo has no clear licence; Yale
  papers have no online portrait. E9_25 rides BMS Table 14.2 notes page
  (`bmsq-0908`) as a groups-mode KS. Do not use a different Triffin
  image without a licence.
- Identity audit on every legible-text image (read what the image itself
  prints; credit text is content). No substitutions, no repeats.

## 3. Shot list — 52 shots

`runtime/e9/frozen/shotlist.json` (sha
`35cf39f7f7b30c2a67a08d71a1e0fb877ddb4ba09f7f50e2f982e079cabb3322`),
bound to the 108 sealed sentences and the master's ASR word timings
(`frozen/cues.json`, 108 spans tiling [0, 565.92], 89.9% token match).

Template mix: 21 KineticStatement (5 groups-mode) · 13 NumberCard ·
5 QuoteCard · 4 charts (BarChart, SlopeChart, LineChart, MoneyFlow) ·
5 DocPage · 2 PhotoCard · 1 EndCard · 1 PhotoCard opening card.
46 assets used, 0 dups, 0 unused.

- DocPage moves (vary, no two adjacent share one):
  E9_08 push-in · E9_10 push-in · E9_11 pan-v WITH BAND (gold-stock
  monthly table, band from the OCR line record, zoom=1.25) ·
  E9_34 push-in · E9_40 pan-v WITH BAND (EO 11615 operative text,
  band from the OCR line record, zoom=1.25).
- Count anchors are explicit (a2 = a1 + window), not natural figure-span,
  except E9_30 which keeps its natural anchor.
- R8-F4 decimal-count fixes (integers in a smaller unit): E9_18 3.35× →
  335% · E9_19 $4.5B → $4,500M · E9_29 $2.2B → $2,200M.
- Triffin quote (193 chars) split into two QuoteCards (180-char limit).

## 4. D15 asset mix (real shot list)

`tools/asset_mix.py`: TEXT_PAGES_FLAT **39.233%** (222.0 s) — PASSES,
margin 4.4 s · TEXT_PAGES_SUBJECT 14.354% · PEOPLE 0.9% · OBJECTS_PLACES
36.683% · GRAPHICS_ONLY 8.864%. Total 565.934 s. No waiver.
The first build measured 45.9% flat; the fix was data-level: all 4 charts
moved to photo backings (−71.9 s), 7 of 13 NumberCards photo-backed,
6 ride BMS table pages, 2 table KS shots became DocPages.
Durations are locked by the sealed narration + ASR, so the mix cannot
drift unless the shotlist changes; any shotlist change must re-run
asset_mix.py. The thin margin is recorded.

## 5. Machine checks

| Check | Result |
|---|---|
| Gate-4 stage preflight | exit 0 (friction record `runtime/e9/frozen/preflight-gate4-record.txt`) |
| validate_shotlist | PASS — 52 shots, 108 cues exactly once, 46 unique assets, all text within limits, all holds satisfy D6 (validator's own D6) |
| build_manifest | OK — 305 elements (`frozen/manifest.json`, sha `36747f65…`) |
| geometry_check (with --assets-dir) | OK — every resolved box in frame, focals contained, bands land in the safe frame |
| check_render (samples) | ADJUDICATED (2) — A–C, E–I PASS; D highlight proofs on E9_11/E9_40 fail only because both bands are taller than the frame at pan zoom (no vertical surround strips exist — a measurement limitation). Frame-verified (E9_11 frame 514 shows the band; E9_40 R−B delta −1.9 → +8.3 → +11.0) and pre-registered in `adjudications.json` (ADJ-E9-D11 bound to SampleD sha `25d15cca…`, ADJ-E9-D40 bound to SampleM sha `f6af6b7b…`); re-run with `--adjudications` exits 0 |
| final_gates (samples) | PASS — 11487/11487 frames, vdur 382.90 / adur 382.89, 0 silence, 0 black, LUFS −14.8, TP −1.63 |
| small_speaker_check | PASS — REL −13.81 (approved −13.83 ± 1.5), band loss −2.57 dB, mono 0.0, LR 1.0, 79 gaps ≥0.7 s, gap recovery 0.987 |
| still_preflight | **FAIL — word-sync layer (BLOCK-1, §6). No record written.** Validator/layout/geometry layers inside the same run reported PASS; window-gates and asset_mix layers were never reached |
| window_gates (standalone) | plate_lead PASS (0) · **text_hold FAIL (1: E9_50, FIX-READY-1, §6)** · band_draw PASS · count_window PASS · first_reveal PASS |
| asset_mix (standalone) | PASS — 39.233% flat (see §4) |

Samples: 16 windows A–P, 382.9 s at 960×540, rendered in 713.9 s
(19 chunks, all 16 joined). File `runtime/e9/frozen/audio-samples/e9-samples.mp4`
(sha `a637031b…`). Audio master on the samples file: LUFS −14.8
(target −14.5 ± 0.5), TP −1.63 dBTP (≤ −1), REL −13.81 dB
(approved −13.83, Δ +0.02). Review encode `e9-samples-review.mp4`
(CRF 30, sha `3609a5c8…`) for the coordinator's cold reviews.
Full-proxy render: 6 segments, 52 shots, 16,978 frames, exit 0
(`runtime/e9/frozen/render-full/`) — for the stills review only; it is
NOT the Gate-5 full render (no audio, no captions).

## 6. Defects — two library blocks, one ready data fix

### BLOCK-1 — v2.4 word-sync layer false-fails (SEAL-BLOCKING)

`still_preflight.py` FAILS at the word-sync layer: 94 violations in 11
words-mode shots (171 words checked). **Zero timing violations, zero
token-integrity violations, zero cross-shot staleness violations** — all
94 are pairing failures in four classes:

1. **Display digit tokens** the auditor cannot pair: `1944`, `44`,
   `730`, `1960,`, `1968,`, `1960`, `10,`, `1971,`, `15`, `14`,
   `1973,`, `1944`, `1974,`, `$35.`, `$40`, `$42.22`. The auditor's
   `expand_atom` expands ASR digit atoms to word forms but never expands
   display digit tokens, so `1944` vs the expanded
   `one thousand nine hundred forty four` never matches — and the pairing
   pointer then desyncs through the rest of the shot (the cascade).
2. **Glued multi-word ASR atoms** the auditor cannot split: `at $35.`
   (171.941), `to $40` (159.241), `to $42.22` (506.881–508.821) — 25 such
   atoms in `asr-words.json`. The build split these atoms' spans between
   words; the auditor consumes whole atoms only.
3. **ASR spelling variants the voice stage already adjudicated**:
   `defences` vs ASR `defenses` (E9_13), `Connally` vs ASR `connolly`
   (E9_31b, E9_41, E9_49) — the DISPLAY_FIX spellings, adjudicated
   non-deviations at the voice stage (the voice said the right words;
   the ASR misspelled them).
4. The cascade after each first failure.

**The shotlist's word reveals are CORRECT.** Every checkable display
onset equals the ASR onset exactly (13/13 digit tokens, e.g. E9_07
`1944` display@58.5 = ASR atom `1944`@58.5; E9_13 `defences`
display@153.941 = ASR `defenses`@153.941; E9_49 `Connally's`
display@544.841 = ASR `Connolly's`@544.841). Full violation list:
`/tmp/e9-wordsync.txt`.

This is a v2.4 tool bug in a layer E8 never ran (the v2.2 preflight had
no word-sync layer); E9 is the first episode to exercise it, and the
fix build's acceptance test never ran word-sync against a real episode's
ASR. `still_preflight.py` states "there is no bypass flag" — the layer
cannot be skipped, and a missing `--asr-words` fails closed. No
preflight record was written, so the scene_sample seal has no
`--preflight` to bind.

Decision needed (coordinator/council): fix `word_sync_audit.py`'s
pairing (expand display digit tokens the same way ASR digit atoms are
expanded; split glued multi-word ASR atoms; tolerate the
voice-stage-adjudicated spelling variants), or pre-register an
adjudication for the word-sync layer for E9 bound to the shotlist hash.
Do NOT edit the shotlist spellings or the sealed ASR file to appease
the auditor.

### BLOCK-2 — NumberCard labels E9_16 and E9_46 lose their last word (SEAL-BLOCKING)

The render shows E9_16's label as `the Fed's gold` (shotlist and
manifest say `the Fed's gold count`) and E9_46's as `London` (shotlist
and manifest say `London gold`). The other 11 NumberCard labels render
in full. Frame-verified twice (extracted stills + independent
frame-number-selected frames SegC n=375, SegF n=1574).

Root cause, measured precisely: the layout sizes single-line text boxes
to its own metric measurement with **zero slack** (`layout.mjs`
`measureText` equals the box width to 0.5px on every label), and the
browser renders a few px wider on these two strings — the layout's
metrics come from `font-metrics.json` sourced from `EBGaramond400i.ttf`
(an italic file) while the browser renders the Fontsource EB Garamond
400 normal woff2. Browser-equivalent measurement with that exact woff2
(34px + 2.04px letter-spacing): E9_16 300.5px vs box 297.1px (+3.4),
E9_46 190.8px vs box 189.6px (+1.2); the other 11 labels sit 3.3–24.2px
UNDER their boxes. The prediction matches the observed renders on all
13 labels. `TextEl` uses `whiteSpace: pre-wrap` + `overflow: hidden` in
a single-line-height box, so an over-wide label wraps its last word to
a clipped second line.

The `fitGuard` backstop (browser re-measure, should throw) did not
fire — the render exited 0. Likely skip path: the font-load probe
string (`FONT_LOAD_PROBE`) contains almost none of the labels'
lowercase glyphs, so `document.fonts.check` for the exact text plausibly
fails and fitGuard skips the measurement (its own documented skip mode).

No data-level rewording is provably safe. Every candidate was measured
both ways (layout `measureText` vs woff2 browser-equivalent, difference
must be ≤ −5px for safety): `the Fed's count` +4.3 (would wrap),
`the Fed's gold` −0.7 (thinner than the observed safe floor of −3.3),
`the Fed's own count` +7.0 (would wrap), `Fed gold count` +2.1 (would
wrap), `London` +2.1 (would clip its final `n` — a single word cannot
wrap, it clips), `gold in London` −2.4 (too thin), `London gold price`
+1.7 (would wrap). The zero-slack box design makes every label a coin
flip within ±7px.

Decision needed (coordinator/council): add slack to single-line text
boxes in `layout.mjs` (or make the label box use the browser's
measurement), and fix `fitGuard` so its browser re-measure actually
fires on marginal strings. This is a frozen-library change during the
stability count — it needs the council's decision, not a unilateral fix.

### FIX-READY-1 — E9_50 attribution text_hold short by 0.3s (DATA FIX, ready)

`window_gates` text_hold FAIL (1 violation): E9_50's attribution
`ATTRIBUTED TO JOHN CONNALLY — ROME, 1971` (7 words incl. the em-dash
→ 2.8s required) holds 2.50s after full reveal (reveal [0.9, 1.4],
out 3.9). The shot is 3.9s, locked by the narration. Exact fix:
attribution reveal `[0.9, 1.4]` → `[0.4, 0.9]` (hold becomes
3.9 − 0.9 = 3.0s ≥ 2.8s). The quote itself passes (9 words, hold 3.7s
≥ 3.6s). **Not applied yet:** changing the shotlist now would desync
it from the already-rendered samples/stills/pack, which are mutually
consistent; the fix rides with the re-render the two library blocks
already force.

## 7. Stills review (own viewing)

156 stills (52 shots × start/mid/final), 18 contact sheets, viewed at
full 1920×1080 resolution. Pack `stills-pack.json` (sha
`50051e86…`). Muted probe: **15/17 MATCH, 2/17 MISMATCH**
(`muted-probe-results.json`) — the two mismatches are BLOCK-2.
Otherwise: every final still legible, no clipped text elsewhere, no
black screens, no empty plates, no repeated images, credits bottom-left
with the vertical gold bar, counters count and hold their final value
(E9_29 $1,625M → $2,200M; E9_30 $71M → $749M → $750M; E9_35 $132B →
$143B; E9_38 $27.6B → $34.3B; E9_43 $14 → $38), DocPage bands draw
progressively (E9_11, E9_40 frame-verified), charts draw on
progressively (E9_12, E9_22). No shot-list-level defect was found
besides BLOCK-2 and FIX-READY-1; no re-render was done for them, for
the reasons in §6 (both ride the council-decided re-render).

## 8. What remains (in order)

1. **Coordinator decision** on BLOCK-1 and BLOCK-2 (library fix vs
   adjudication) — the only remaining step before the chain can move.
2. Apply FIX-READY-1 (E9_50 attribution reveal [0.4, 0.9]) with the
   library fix, in `spec.py` + rebuild the shotlist.
3. Rebuild manifest, re-run validator + window_gates + asset_mix;
   re-run `still_preflight` (must produce a bound record this time).
4. Re-render the affected samples (at minimum the samples containing
   E9_16, E9_46, E9_50 — F, O, P; a full samples re-render is cleaner
   and re-registers the check_render adjudications if their hashes
   change), re-run check_render + final_gates + small_speaker_check.
5. Re-extract stills, rebuild the pack, redo the muted probe.
6. Coordinator runs the D13/D14 browser cold reviews (gemini-web
   mandatory + chatgpt-web) on the NEW samples file + stills pack,
   writes `cold-review-triage-samples.md` + the stills triage.
7. Seal scene_sample via `episode_state.py` (mirror E8's flags),
   CLI check, commit, push.
8. Then Gate 5 (full render), cold review of the full file, final
   package (captions + tags read-back verified, 3 title/thumbnail
   pairs), schedule to the next free 16:00 ET slot, flag A/B + location
   as the owner's only clicks.

## 9. Files

- Packet (this directory): `hero-chart-data.csv/.md`,
  `adjudications.json`, `stills-pack.json/` (pack.json, questions.json,
  sheet-00…17.jpg), `muted-probe-results.json`,
  `scene-sample-record.json` (DRAFT, BLOCKED), `scene-build-report.md`
  (this file).
- Runtime: `runtime/e9/frozen/shotlist.json`, `pool.json`, `cues.json`,
  `manifest.json`, `audio-samples/e9-samples.mp4` (+
  `e9-samples-review.mp4`), `render-samples/` (SampleA–P.mp4,
  `segments.json`), `render-full/` (6 segments, 52 shots),
  `stills/` (156 PNGs), `preflight-gate4-record.txt`.
- Evidence (temp, not in the packet): `/tmp/e9-wordsync.txt`,
  `/tmp/e9-window-gates.json`, `/tmp/e9-nc-labels-sheet.png`,
  `/tmp/e9_16-f375.png`, `/tmp/e9_46-f1574.png`.
