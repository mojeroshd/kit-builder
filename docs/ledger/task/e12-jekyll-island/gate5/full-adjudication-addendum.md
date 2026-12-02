# E12 Gate 5 — full-render adjudication, addendum (Sim's conditions A + B)

Sim (standing شورا voice) replied CONDITIONAL ACCEPT on 2026-12-01
(chat https://www.sim.ai/workspace/77b1235e-c99b-4f3c-899d-f9b6ab75f4a0/chat/a73ff642-29f5-49e8-a02a-7bd0be98b10e).
Xingchi replied ACCEPT, scoped to this render (runtime/e12/full-render/shora-full-reply.md).
This addendum answers Sim's conditions with evidence. Duck's vote is still open.

## Condition A — the 7 new highlight shots ARE whole-shot bands (per-shot proof)

Source: the render manifest the checker itself consumed
(runtime/e12/full-render/manifest.json, pulled from the box's inputs/;
inputs.zip sha256 953008393604f31b3f31f27c1897fc478d54c91af4742b90416cbdfd9a53237e)
and check_render.py L1506–1543 (oracle: full frame = band_to−5, reference =
band_to+1, both as shot-relative local frames added to the shot's segment start).

| shot | band frames (manifest) | shot frames | ref frame = band_to+1 | oracle delta (outcomes) | early frame (+0.5 s) |
|---|---|---|---|---|---|
| E12_28 | 0–373 | 373 | E12_29 frame 1 | 1.9 | band painting §66 lines 1–5 |
| E12_29 | 0–234 | 234 | E12_30 frame 1 | 2.8 | band painting §68 lines 1–5 |
| E12_30 | 0–140 | 140 | E12_31 frame 1 | 1.1 | band painting §55 lines 1–6 |
| E12_31 | 0–252 | 252 | E12_32 frame 1 | 0.0 | band painting proviso, all 8 lines started |
| E12_38 | 0–184 | 184 | E12_39 frame 1 | 0.0 | band painting voting passage, draw front mid-line |
| E12_40 | 0–304 | 304 | E12_41 frame 1 | 0.0 | band painting §24, draw front mid-line |
| E12_60 | 0–436 | 436 | E12_61 frame 1 | 0.0 | band painting §71 word by word, draw front mid-word |

Every band starts at frame 0 and ends at the shot's last frame — the defect
applies to all seven, exactly as stated. The checker's own reported probe
frames corroborate the arithmetic (full = band_to−5: E12_28 frame 368 = 373−5;
E12_29 frame 602 = segment start 373 + 229; E12_30 742; E12_31 994; E12_38
2210; E12_40 2795; E12_60 1485 in its segment). All seven deltas fall in the
known 0.0–4.5 range. Early frames (frames-full/E12_{28,29,30,31,38,40,60}-early-*.jpg,
extracted from the local final.mp4) show the band present and drawing on from
the shot's start, in reading order — no late-appearing band in any of the seven.
Condition A is met for all seven shots; no shot flips to REJECT.

## Condition B — the 12 smoke names on the full render

The full run flags the same 12 names with the same failure lines:
5 doc_zoom_centre (E12_14, 37, 45, 69, 73 — identical lines) and 7 highlight
(E12_20–24, 26, 27; E12_20's "no ink on the reference frame" variant line is
identical to the smoke record; deltas 1.5, 2.2, 2.4, 0.0, 3.3, 4.5 — all
inside the smoke-recorded 0.0–4.5 range). Manifest identity (the alternative
Sim offered) is proven independently: the smoke and the full render consumed
the SAME inputs.zip (sha verified above — pushed once, never re-pushed) and
the SAME sealed shotlist (Gate 4 seal, shotlist sha bf6727030199…), so the
manifest entries for those shots cannot have changed between renders.
Caveat, stated plainly: the smoke check_render outcomes JSON was not retained
locally, so per-shot smoke deltas survive only as the recorded 0.0–4.5 range;
the manifest-identity proof is what carries this condition. Condition B is met.

## Condition C — bitrate release needs the owner's own E12-only ruling

Accepted and corrected. Sim and Xingchi both note the Episode 11 ruling was
episode-only and cannot be cited as precedent for Episode 12. The bitrate
release (7,901 vs 8,000 kbps, 1.24% under, proven pin cause) is therefore a
RECOMMENDATION to the owner, not a grant: the owner gives his own episode-only
ruling for Episode 12 when he views and approves the film. The viewing message
will ask for it explicitly, and will also ask him to look closely at the
busiest scenes for compression artefacts (Sim's real-world check behind the
number). The v2.12 encoder fix must leave real headroom (target 8.5M or more)
plus a test showing the average lands above 8,000 kbps — updated in
runtime/v212-shora-brief.md.

## Flash — authority corrected

Sim's correction accepted: the flash FAILs (4 within 0.267 s at ~6.8–7.067 s)
stand under the owner's 2026-11-30 closure of the flashing-light topic
(general scope, all episodes), NOT under the Episode 11 ruling. The viewing
message will state the finding and its timestamp so the record says he viewed
with it known.

## v2.12 additions from Sim (folded into runtime/v212-shora-brief.md)

- Negative controls for the fixed checks: the highlight check must still FAIL
  on a deliberately missing band and on a late-appearing band; the centre
  check must still FAIL on an off-centre push-in.
- Limits on the named-FAIL adjudication path: each named FAIL tied to the film
  hash and to hashed evidence frames; lapses at the end of the episode; can
  never cover a class of FAILs, only individual names.
- Xingchi's caveat stands alongside: two stills per shot prove coverage at
  those instants, not reveal timing or sweep behaviour — the owner's viewing
  must explicitly cover the 7 new highlight shots' band timing/onset (added to
  the viewing checklist alongside the 12 smoke shots).
