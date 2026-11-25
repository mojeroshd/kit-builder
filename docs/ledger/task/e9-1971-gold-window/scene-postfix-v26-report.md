# E9 cold-review fixes on Frozen Format v2.6 — report (2026-11-25)

Companion to `scene-rerun-v26-report.md` (left untouched). The two cold
reviews (ChatGPT route `fc75a4a`, Gemini route `a29d085`) accepted five
defects. This step fixes them in the shotlist DATA only — no library or
template change (library stays v2.6, kit main `1a8ee7c`). All changes are
in `runtime/e9/frozen/build/spec.py`; the shotlist was rebuilt with
`build_shotlist.py` and the diff against the previous shotlist proves
exactly four shots changed (E9_03, E9_24, E9_32, E9_49), pool
byte-identical. **scene_sample is NOT sealed** — the coordinator runs a
focused cold re-review of the changed windows first.

New hashes: shotlist `bf1a4e9e9065b733da88af5d20336c78626698f75b514260990e4ce10f034db4`
(was `0021c723…`) · manifest `9a261353fda2bb8a24abda888eff641ace16b2df6677576183ec88441dfe77ff`
(was `447448e4…`; 308 elements, was 305) · samples file
`1fc761ff3a28a5ed3cb2db4f3a6d42504806e709d48a066648deb1fa0d1be972`
(was `d89242da…`) · review encode `2bde5a2a9437dc6fcecc2de3671aa8868bf5ca16d45c97f9474a40bb723cc528`
· stills pack `498d05c2b13766b74ad19be99f696de4997bf70e9adf58c99f3d289a417985ae`
(was `67d6408f…`) · preflight record_sha256
`3a9a8116ff5267bf9561e0434a2f5122e840a0bc8111372963eda80988bc82a9`.

Before/after frames: `runtime/e9/postfix-evidence/before|after/`
(before = the v2.5 stills of record; after = new full-res stills +
frames extracted from the new samples file by frame number).

## Fix 1 — E9_32, plate across Nixon's eyes → zone "lower" (headline defect fixed; residual recorded)

- Change: `statement.zone` center → **lower** (spec.py, KSG). Text,
  timing, style identical.
- Before: plates y 363–631 (1080p), centred on the eyes — eyes behind
  the plate in both mid and final held states.
- After: plates y **622–890**. Frame-verified at full res (final +
  mid stills) and at sample resolution (samples frame 6930):
  **both eyes and the brows are fully visible for the whole hold.**
- Residual, stated plainly: the plates now cross the LOWER face
  (nose, mouth, chin). A fully face-clear placement does not exist
  for this shot in the frozen format: the source is exactly 16:9
  (640×360 — zero crop slack, so focal cannot move the face), the
  face spans ~4%–93% of frame height, and zones left/right fail the
  statement fit at the 40 px font floor (manifest-verified:
  "text does not fit … maxWidth=968 maxLines=3 minSize=40"). Lower
  is the only zone that clears the eyes. The focused cold re-review
  judges whether this placement is acceptable.

## Fix 2 — E9_49, plates across Connally's mid-face → zone "left" (eye/nose/mouth clear; front-edge residual)

- Change: `statement.zone` center → **left** (spec.py, KSW). Text,
  timing, style identical; the statement re-wraps to 3 lines at the
  side zone's 54% measure.
- Before: plates x 208–1712 across the middle of the profile (cheek +
  nose bridge), y 395–598.
- After: plates x **73–1070**, y **345–649**, hugging the open wall
  on the left. Frame-verified at full res (final + mid) and at
  sample resolution (samples frame 10944): **the eye, the nose, the
  mouth, the chin and the cheek are all visible**; the two long
  lines' plates still cross the profile's front edge (forehead /
  top of the nose bridge silhouette).
- Alternatives measured and rejected: zone "lower" puts the plates
  across the nose tip and the mouth (worse); zone "right" sits on
  the head itself; focal shifts either crop the eye out of frame or
  move the face into the plates. No zone clears the whole face in
  this framing (the profile head fills the right ~60% of the frame;
  the statement needs ~52% of frame width at the font floor).

## Fix 3 — E9_03, plate across the lower face/chin → zone "lower" (fully fixed)

- Change: `statement.zone` center → **lower** (spec.py, KSG).
- Before: plate y 446–547, crossing the chin (registered face bottom
  562).
- After: plate y **705–807**, over the torso and the held speech
  paper. Frame-verified at full res and at sample resolution
  (samples frame 726): **the whole face — eyes, nose, mouth, chin —
  is clear.** No residual.

## Fix 4 — E9_12 SlopeChart crossing — NOT FIXED (blocked; no data-only representation exists)

- The finding stands (the drawn two-point crossing reads ≈1956; the
  transcribed data crosses Dec 1959–Dec 1960). The requested remedy —
  plot the real yearly series — is **not representable in the frozen
  v2.6 library**, and this step is data-only:
  - `buildSlope` (layout.mjs) builds each line from exactly
    {label, before, beforeText, after, afterText} and draws one
    straight segment between the two columns; the renderer
    (templates.tsx, SlopeChart case) draws only that geometry.
  - LineChart is single-series and capped at 12 points
    (limits.json max_points) — it cannot carry two 22-point series.
  - No other frozen template draws two multi-point series.
- E9_12's data is therefore UNCHANGED (endpoints/labels as before).
  The shot was not re-rendered and its muted-probe entry stands.
- Options for the coordinator (none taken here): (a) a library build
  adding a multi-point series chart — a template escape, شورا
  territory, re-opens the stability question; (b) re-aim the slope
  columns to 1949→1960/61 — changes the endpoints/labels the brief
  said to keep, and would drop the $47.0B 1970 endpoint the story
  lands on; (c) accept the slope chart as an endpoints comparison
  (its documented job in FROZEN_FORMAT_V1.md: "before/after across
  entities") with the crossing DATE carried by the narration only.

## Fix 5 — E9_24 Triffin QuoteCard, missing on-screen attribution → added (fully fixed)

- Change: E9_24 now passes an attribution to the same `qc()` helper
  E9_02/E9_44 use: **"ROBERT TRIFFIN — NOVEMBER 1960"**, reveal
  [1.2, 1.8] — 0.9 s after the quote's reveal start (0.3), identical
  pattern to E9_02 (1.2) and E9_44 (1.2). Wording from claim C12 of
  the claim ledger ("Triffin, November 1960 (verbatim)"), formatted
  NAME — DATE like the other cards.
- Frame-verified at full res (`E9_24__final.png`): the attribution
  renders in gold under the quote, right-aligned, exactly as on
  E9_02/E9_44. E9_25 is unchanged, as instructed. (E9_24 is in no
  sample window — SampleH starts at E9_25 — so its evidence is the
  full-res still; nothing about the samples file changes for it.)

## Re-render scope

- Samples: ONLY SampleB (E9_03), SampleJ (E9_32), SampleP (E9_49)
  re-rendered and re-joined; the other 13 joined files are the
  previous render's (SampleD `501c51b4…` and SampleM `9da27373…`
  re-hashed — byte-identical, so the check_render adjudication
  bindings still match). The samples file was reassembled with the
  unchanged audio chain (build_audio_e9.py; its fail-closed
  verification re-measured LUFS −14.8, TP −1.63, REL −13.81).
- Full-proxy render (stills): ONLY the chunks containing changed
  shots were re-rendered — SegA 0–899 (E9_03), SegD 0–899 (E9_24),
  SegD 1800–2699 + 2700–2982 (E9_32), SegF 1800–2699 (E9_49), each
  frame-verified by the tool. All 156 stills re-extracted; the
  stills pack was rebuilt (new pack_sha256 above).
- One process note: the first samples render attempt was killed by
  an external SIGTERM at startup (no output, nothing written); the
  retry ran per-segment and completed cleanly. No state was harmed —
  the tool clears stale chunk files itself.

## Gate results (all on v2.6, new artifacts)

- validate_shotlist: **PASS** (52 shots, 108 cues covered exactly
  once, 46 unique assets, all holds satisfy D6; run with
  --assets-dir for the focal/face audit)
- window_gates: **ALL PASS** (plate_lead · text_hold · band_draw ·
  count_window · first_reveal)
- asset_mix (D15): **PASS** — text_flat_pct **39.233%** (222.032 s of
  565.934 s), identical to the pre-fix measurement, no waiver
- word_sync (standalone): **PASS** — 444 words, 17 words-mode shots,
  4 adjudicated variant pairs from voice-adjudications.json
  (sha `d6135236…`, bound in the run output)
- still_preflight: **PASS — ALL LAYERS** (validator, layout,
  geometry, word_sync, window_gates, stills_pack); preflight record
  REWRITTEN (`preflight-record.json`: shotlist `bf1a4e9e…`, manifest
  `9a261353…`, pack `498d05c2…`, adjudications `d6135236…`, 52 probes
  bound, record_sha256 `3a9a8116…`)
- check_render: **ADJUDICATED (2)**, exit 0, failures [] — sections
  A–C, E–I PASS; **section J PASS** (44 single-line elements checked
  on the rendered files); section D's two highlight proofs covered
  by ADJ-E9-D11 / ADJ-E9-D40, which **VALIDATE** under v2.6's
  git-proven pre-registration (their bound SampleD/SampleM hashes
  are unchanged by this fix). Outcomes:
  `runtime/e9/frozen/check-render-samples-postfix.json`.
- final_gates: **PASS** — 11487/11487 frames, silence_events 0,
  black_events 0, LUFS −14.8, TP −1.63 (new samples file)
- small_speaker: **PASS** — REL −13.81 (approved −13.83 ± 1.5);
  `runtime/e9/frozen/small-speaker-samples-postfix.json`

## Stills / probe

- The four changed shots' stills (start/mid/final) were re-viewed at
  full 1920×1080 — verdicts in Fixes 1, 2, 3, 5 above. No new defect
  in any changed shot (no clipped text, no credit collision, no
  empty plate; E9_49's third line "that autumn" is a two-word line,
  inside the orphan rule).
- Muted probe: the probe's 17 questions cover none of the changed
  shots (E9_03/E9_24/E9_32/E9_49 have no probe questions), and
  E9_12 — the one changed-shot candidate with a question (Q-E9_12) —
  is unchanged by this step (Fix 4 blocked). All 17 results
  therefore stand as MATCH; `muted-probe-results.json` was updated
  only to bind the new pack_sha256 and to record this note.

## State

scene_sample is **REVIEW-READY-ON-V2.6-POSTFIX, NOT SEALED**. Next:
the coordinator's focused cold re-review of the changed windows
(SampleB, SampleJ, SampleP + the E9_24 still), then the seal.
