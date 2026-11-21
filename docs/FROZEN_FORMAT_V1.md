# FROZEN FORMAT v1 — the production method

Adopted 2026-11-21 (owner approval; see docs/DECISIONS.md). Built after
Episode 6 was rejected twice as patched bespoke code. The diagnosis
(lesson L366): every episode was a new program of ~100 hand-built shots,
checks ran on outputs with proxies after the fact, and fixes edited
shared code with no baseline — so defects recurred in new forms and
detector findings could be adjudicated away. The remedy is this frozen
format: episodes are DATA (a JSON shot list) rendered by a small library
of pre-tested templates, with fail-closed checks that cannot be
explained away. A new defect produces a new construction constraint or
a new automated test — never a new remembered rule.

Library: `TOOLCHAIN/FROZEN_FORMAT_V1/` (templates + layout engine +
tools). Host projects vendor `src/` via `tools/sync_library.py` and the
vendored `@remotion/layout-utils` (see Audio/verification notes below);
they never install the library as a package.

## The eight templates

All limits are HARD: the shared layout engine (`src/layout.mjs`) throws
on a violation and the render fails. The same engine computes the
render-log manifest, so the manifest and the render cannot disagree.
Text measurement is deterministic: per-character widths measured from
the channel TTFs with PIL (`tools/measure_fonts.py` →
`src/font-metrics.json`; charset covers Latin, Latin Extended, Greek,
Cyrillic and the channel's symbols), with a 1.05 width safety factor.
As a second path, every placed text is re-measured in the browser with
`@remotion/layout-utils` `fitText` / `fitTextOnNLines`; a measured
overflow throws (fit-or-fail). Font sizes in limits are px at 1080p.

Shared by construction: one text zone per template region (no text
overlaps), a plate behind any text over a photo, the source credit
always inside the safe area on its own plate, every text held ≥ its
reading time (D6: words ÷ 2.5/s, floor 1.2 s; a "word" is a token
containing a letter or digit), no free x/y positioning anywhere, and
text is never transformed — the camera moves background layers only.

Camera: PhotoFull drift and MapShot moves follow a baked
critically-damped spring (`src/camera.mjs`, ω ≈ 6, motion history baked
at 240 steps/s, frame-deterministic). The MapShot carries the series
motif: a gold coin travels the route and each documented point glows as
it passes.

| Template | Content | Hard limits (selection) |
|---|---|---|
| PhotoFull | archival photo, spring drift, ≤1 caption | caption ≤60 chars, 1 line, ≥28px; credit in safe strip |
| PhotoCard | photo + one card | title ≤56 chars / ≤2 lines ≥38px; subline ≤70 chars; card 44% width; side=right forbidden with a credit |
| DocPage | document image + OCR highlight band + optional caption | band = exact line boxes in [0,1] image coords; caption ≤80 chars; doc ≤94% W / ≤90% H (80% with caption) |
| MapShot | period map + animated path + one label | label ≤48 chars (optional); path points are documented locations only |
| NumberCard | hero number (counting allowed) + label, on matte | value ≤12 chars ≥84px; label ≤60 chars; no asset, no credit |
| QuoteCard | quotation on photo/matte | quote ≤180 chars ≥32px; attribution ≤48 chars |
| KineticStatement | one short statement, word-group reveals synced to narration | ≤9 words, ≤64 chars, ≥44px; groups concatenate exactly to the statement |
| EndCard | next-episode hook | exactly one, always last; fixed "NEXT" kicker; title ≤48 chars; subline ≤64 |

Complexity budgets (validator + render checker, adapted from
diagram-design's layout budget): ≤7 elements per shot, ≤3 text elements
(incl. credit), ≤2 focal text elements (credit and the EndCard kicker
excluded). Split, don't cram. Static-first contract: every shot must
have an instant where all its text is fully revealed together for
≥0.3 s — the frame is complete with motion removed.

## Episode = JSON shot list

`{shot_id, template, start, end, duration_s, narration{cue_id|cue_ids},
asset_id, asset{file}, credit, props{...}}`, windows in shot-local
seconds. Mapping an existing design onto the templates (pilot rules,
`runtime/e6/frozen-pilot/build_shotlist.py` is the reference
implementation):

- elements belong to their recorded shot (0.1 s reveal tolerance), else
  to the shot containing their reveal;
- a shot's primary text is held to the shot's end; a reveal may be
  compressed, or shifted earlier by ≤0.35 s (logged), to meet D6 inside
  its shot — beyond that the element is dropped and recorded;
- doc shots and shots with a kept OCR band → DocPage; mapflow →
  MapShot; any counter → NumberCard (largest wins); kinetics join into
  one KineticStatement; a kinetic that cannot meet D6 in its shot
  merges with the following shot (same beat only; never swallowing a
  doc/map/counter shot or the EndCard) — one frozen shot then covers
  several cues, tiled exactly;
- everything dropped in mapping is listed in the mapping report.

`tools/validate_shotlist.py` runs BEFORE any render and fails closed:
known templates; every asset in the pool manifest with verdict PASS
(the identity audit's read of the image itself) and its file on disk;
no asset repeated; every narration cue covered exactly once (split or
merged shots must tile cue spans exactly); timeline tiles with no gaps;
all text within template limits; D6 holds; band geometry; kinetic group
concatenation; complexity budgets; static-first; ≤1 EndCard, last.

## Audio by construction — narration + music only

No sound effects anywhere (owner's standing order, 2026-11-21; the
channel's two-note "gold motif" sting `motif.wav` is banned by name —
it is not in this library and must never be placed). One music bed
scored to the beat tension arc (E6: the in-house synthesized chord-pad
bed from the episode's music-arc plan, generated with ffmpeg lavfi —
source recorded in the episode record). Fixed mix recipe:

1. slice narration (sealed flat master) and bed over the segment window;
2. set the bed gain so the MEDIAN per-moment margin (400 ms windows,
   speech-active = narration RMS ≥ −50 dBFS) is 20 dB under speech;
3. verify the bed is clearly audible in narration gaps (report the
   pooled bed RMS over inactive windows);
4. loudness to −14 LUFS, true peak ≤ −1.5 dBTP, verified by
   measurement: loudnorm toward the target (the narration master's
   crest ≈17.7 dB exceeds a linear lift, and loudnorm's normalizer
   plateaus ~1.3 dB short — measured), finished with a measured gain
   trim through a peak limiter at −2.5 dBFS (the ceiling leaves room
   for AAC's intersample overshoot);
5. mux without `-shortest`, audio pre-cut to the exact video duration.

## Verification (fail-closed; nothing may be adjudicated away)

- **Appearance audit** — `tools/build_manifest.mjs` runs the layout
  engine over the shot list; `tools/check_render.py` compares manifest
  vs shot list exactly, checks text overlap / safe margins / font
  floors / plate-required roles / complexity caps, and (with
  `--segments`) probes one rendered frame per element per sampled shot:
  the element's box must show real content. A designed element that
  never reaches the screen fails the run.
- **Final-file gates** — `tools/final_gates.py`: decoded frame count ==
  plan; audio duration == video duration (±0.5 s); silencedetect — no
  run ≥5 s; blackdetect — ANY event ≥1.0 s FAILS; loudness within
  −15.5..−12.5 LUFS for the −14 target; true peak ≤ −0.9 dBTP.
- **Contact sheets** — `tools/contact_sheets.py`: frames at 10/50/90%
  of every sampled shot beside its spec, reviewed in full by the agent
  before delivery.
- **Golden renders** — `goldens/` holds one 1920×1080 still per template
  with fixed props (`golden-props.json`, frame 150) and a SHA-256
  registry (`goldens.json`). Any template change must regenerate them
  and report `tools/golden_diff.py` output.

## STAGE_RULES triage appendix

Each of the 44 rules of docs/STAGE_RULES.md, classified for this
method: **C** = construction (the format/process makes violation
impossible), **A** = automated test (a fail-closed check), **W** =
human watch (one of the seven watch items below). STAGE_RULES itself is
unchanged (its F5: new checks need the owner's approval; the frozen
checks live here until he adopts them there).

Watch list (the only human checks):
W1 Watch the samples end-to-end (story, sync, muted sense, cold open,
full-rubric moving review). W2 Read every new document image's printed
text against its scene (identity). W3 Listen: music audible in gaps,
nothing draws attention under narration, voice joins natural. W4 Read
the package text (titles, description, captions, credits). W5 Judge the
three title/thumbnail pairs as a viewer. W6 Hero moments land; the
end-card hook is clear. W7 Spot-check the topic and three numbers
against the claim ledger.

| Rule | Class | Where it lives |
|---|---|---|
| T1 | W7 | topic judgment is a human call |
| T2 | A | claim-ledger completeness in the packet record |
| T3 | C | origin labels are record fields, not prose |
| T4 | W7 | entity fidelity spot-check |
| M1 | A | comparison record fields + gate preflight |
| M2 | W7 | comparison content is judgment |
| M3 | A | episode-state ordering (comparison before text_lock) |
| X1 | A | review sheet presence/shape in the record |
| X2 | A | watch items resolved or waived before the lock seals |
| X3 | A (+W7) | claim mapping + verbatim checks; spot-check by ear/eye |
| X4 | C | duration plan binds to the script; no stretch/pad route exists |
| X5 | A | mechanical verbatim-substring check |
| V1 | A | episode-state machine check (main takes ≤2; repairs logged) |
| V2 | C | one flat style string in the voice plan; no per-section route |
| V3 | C | route fixed in the tooling (Charon + groq_whisper) |
| V4 | A | plan-before-synthesis journal binding |
| V5 | W3 | listen-through at joins (ASR diff is the automated half) |
| V6 | A | repairs require proof + repair log in the gate |
| V7 | A | alignment exclusions recorded by the ASR tooling |
| D1 | W6 | hero craft is judged, not measured |
| D2 | C | the motif IS the MapShot coin + ledger-style NumberCard |
| D3 | C | MapShot is the only flow treatment; no boxes template exists |
| D4 | A (+W2) | validator: pool verdict PASS + no-repeat; licence in manifest |
| D5 | C | credits render from record fields, in the safe zone, or not at all |
| D6 | C | layout enforces the hold; validator + manifest verify it |
| D7 | C (+A) | band geometry comes from OCR line boxes; plates by construction; OCR battery verifies |
| D8 | W1 | muted-viewing sense is judged on the samples watch |
| D9 | C | EndCard template, exactly one, last (validator) |
| D10 | C (+W3) | beat-plan bed + fixed mix recipe; margins measured per-moment |
| D11 | W1 (+C) | cold open judged on the watch; no static frames — every template animates |
| D12 | A (+W1) | the frozen gate suite at sample time (validator/manifest/probe/final gates/sheets) |
| F1 | A | episode-state ordering (full render requires scene_sample) |
| F2 | C | guarded render entry; host project renders local assets only |
| F3 | A | chunk hashes + decoded-frame-count equality (final gates) |
| F4 | C | deterministic renders; golden diffs guard template drift |
| F5 | C | this doc is the closed check list; additions need owner approval |
| F6 | W1 (+A) | moving-video review on the watch; machine QC automated |
| P1 | A | uploader privacy guard (private + publishAt, ≤1/day) |
| P2 | A | channels.list verification before upload |
| P3 | A | captions read-back verification |
| P4 | W5 (+A) | pairs judged by eye; file constraints checked mechanically |
| P5 | A | Gemini QC budget enforced in code; 429 = hard stop |
| P6 | A | versioned private releases; never replace |
| P7 | C | English language defaults built into the uploader |
