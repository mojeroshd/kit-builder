# E12 Gate 5 — full-render شورا synthesis (2026-12-01)

Film: final.mp4, 606,701,030 B, sha256
aa1c600bef31919eaea4d40d6fb7aeb28ae4c8a59c912ae3b20619e3075a95d2,
17,929 frames. Run record unsigned (no HMAC key on the box; sealed locally
at record time, E11 precedent). Gates: check_render 19 FAILs (5
doc_zoom_centre + 14 highlight), final_gates 2 FAILs (bitrate 7,901 < 8,000;
flash ×4 at ~6.8–7.067 s); all other checks PASS.

## The three voices — all ACCEPT

- **Xingchi (GPT-6.1 Sol): ACCEPT**, scoped to this render and the named
  findings. All 19 check_render FAILs are false verdicts; the bitrate
  shortfall is accepted for E12 only (E11 is supporting precedent, NOT
  transferable authorization); the flash FAIL is retained as a disclosed
  finding under the owner's 2026-11-30 closure, neither reopened nor
  labelled false. Caveat: stills prove coverage at those instants, not
  sweep/timing — moving-video and independent cold-review requirements
  remain, and the owner's viewing is additional evidence, not a substitute.
- **Sim: CONDITIONAL ACCEPT.** Condition A (prove from manifest + checker
  source that each new band runs the whole shot, the reference is the next
  shot's first frame, the delta is in 0.0–4.5, plus one early frame per
  shot) — MET in addendum 1. Condition B (same 12 smoke names, same values,
  or unchanged manifest) — MET via manifest identity (same inputs.zip and
  sealed shotlist, hash-verified). Condition C (the bitrate release must be
  the OWNER's own episode-only ruling for E12; the council only
  recommends) — by construction, at viewing. Sim's bindings: adjudication
  applies ONLY to film sha aa1c600b…; the stage record must say plainly
  full_render is unsealed and council-adjudicated.
- **Duck (Opus 5.5): ACCEPT, with two conditions before the record
  closes.** Condition 1 (three frames per smoke highlight name from THIS
  film) — MET in addendum 2: 21 frames viewed, no band missing, late,
  misplaced, or too small. Condition 2 (per-shot deltas from the full-run
  JSON, hashed) — MET in addendum 2: outcomes JSON sha
  aff29d07f77a118697d4863af5290cecc58175ee2198425b9110709a77598d23; all 13
  numeric deltas in 0.0–4.5; E12_20's variant line identical to smoke;
  probe frames match band_to−5 (10 exact, 3 within 1 frame of
  fractional-second rounding). Duck's extra items folded in: oracle
  mechanism confirmed (no clamping; E12_27's 4.5 is the coded
  segment-boundary fallback), three extra controls and abuse limits added
  to the v2.12 brief, hash re-checked at upload, flash stated in plain
  words in the viewing message.

## The decision

The film is released to the owner's viewing as an unsealed,
council-adjudicated render. The remaining gates are the owner's own eyes
(19 named shots' motion, busiest scenes for compression artefacts) and
his own episode-only ruling on the bitrate release. If his viewing finds
visible compression artefacts, the bitrate recommendation falls and the
encode pin becomes a fix for this episode.
