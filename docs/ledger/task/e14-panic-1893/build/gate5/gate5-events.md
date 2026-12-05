# E14 Gate 5 — watcher events and decisions (working notes; folded into the packet Gate 5 record)

## Event 1 — DEAD wake ~18:18 EST (hook invocation before any launch)
CONFIRMED PRE-LAUNCH STATE, not a death. The hook was armed while
push.sh was still transferring files (inputs.zip part ~021/039 at
the time). Verification at 18:20 EST: box reachable; /home/boxes/
e14run held only logs/, out/, parts/ (empty); no driver process, no
driver logs, no assembled files — because no driver had been
launched. Nothing died; the hook's dead branch cannot distinguish
"not yet launched" from "died". Lesson recorded: arm the guardian
only after the first driver is launched (or teach the script the
pre-launch state). The hook disabled itself after this wake and was
re-enabled after the smoke launch at 23:27 UTC.

## Event 2 — STALL wake 18:54:20 EST (smoke phase)
FALSE STALL — SLOW GATE PHASE, not a hang. Verified state at the
time: driver-smoke.sh and render_chunks.py alive (elapsed ~24 min,
matching wall time — the box was NOT paused); render_chunks at
9.2% CPU; all 7 SegA chunks rendered and SegA.mp4 (244 MB) joined
at 23:36:55 UTC; run-record.json last written 23:38:36. The
16-minute out/ silence was check_render's frame-probe phase: at
inspection an ffmpeg probe was actively extracting frame 4259 from
SegA.mp4 at 317% CPU. check_render writes its probes to /tmp, not
out/, so the watcher's out/-growth heuristic was blind to the gate
phase. The hung-chunk rule did NOT apply: it requires ~0% CPU
with zero growth >10 min; here the driver held 8.9% and a probe
held 317%. DECISION: no kill, no relaunch — let the gate phase
finish.
FIX: the watcher script was corrected (2026-12-04 ~19:00 EST) so a
poll counts as progress when a Remotion/Chrome render process OR
an ffmpeg frame-probe process is running; a stall now needs out/
stale >15 min AND no render process AND no probe process while a
driver is alive. Dry-run verified silent on the live gate-phase
state ("render healthy, gate/render phase active"); hook re-enabled.

## Event 3 — SMOKE DONE, DID NOT PASS CLEAN (smoke.done 01:07:31 UTC, 2026-12-05)
Smoke 23:27:43–01:07:31 UTC (100 min). gate deps ok, extract ok
(tools=97, src=17), npm ci rc=0, verify-inputs rc=0,
render_chunks rc=1, final_gates rc=1. SegA.mp4 sha
b8efc209917c… (244,353,114 B, 6517 frames, 217.23 s). Run record
pulled locally: runtime/e14/full-render/run-record-smoke.json
(sha fc7c03f2…). Join proof clean: encode_floor PASS, all five
join_proof entries PASS, determinism NOT_APPLICABLE (no
--stills-dir at the join, as designed).

### 3a. check_render — one FAIL, J:E14_04:text_completeness (PROVEN FALSE POSITIVE)
"rendered ink spans 762px of the 886px the text's ink measures
(< 0.88x)". All other sections A–I, K PASS. Frame-verified REAL:
the settled frame (E14_04 end, 32.00 s) shows "$41,340,181"
COMPLETE inside its plate, nothing clipped; mid-count frame
(29.50 s) shows "$41,340,144" complete. Replicating check J's
exact algorithm on the pulled frame measures 764px (checker:
762px; 2px is JPEG-downscale noise). The font-metrics ink of
"$41,340,181" in playfair900 at 150px is 770px — the render
matches the pinned metrics within 1%. The render path (box
fonts, scale, box width) is CORRECT.
MECHANISM: check J's expected span is derived from the manifest
bbox width (942.79/1.05 − bearings = 886px), i.e. it assumes the
displayed string fills its box. NumberCard2 (lib-2.14, the R8-F4
root fix) sizes the value box to the count's WIDEST ENUMERATED
STRING so the plate never reflows mid-count; the final value
"$41,340,181" carries three narrow "1" glyphs and inks only
770px — 86.9% of the widest-string box, just under the 0.88
floor. The widest enumerated string inks ~868px ("$88,888,888").
The checker's model predates NumberCard2 and is wrong for
count-ups: it judges the final value against a box sized for a
different (wider) string. The other three NumberCard2 cards
pass by arithmetic, not by a different mechanism: E14_02 ratio
0.939, E14_31 0.920, E14_70 0.906 — only E14_04's glyph-narrow
final value falls under 0.88. In the FULL film only E14_04
would fail J.
ROOT LOCATION: check_render §J (library v2.5, frozen tools), NOT
NumberCard2 (its widest-string sizing IS the R8-F4 fix and must
not change) and NOT the render path (verified correct). The
correct fix: J's expected span must be the DISPLAYED string's
measured ink (advance − bearings from font-metrics.json, which
the checker already loads), not the bbox width. That fixes the
whole class for every template; for a normal label whose box is
sized to its text the value barely changes.
FIX ROUTE: library route (new version + lab) — the episode must
NOT be patched around it (narrowing E14_04's box to the final
string would reintroduce the R8-F4 mid-count overflow and make
the manifest lie about the space the value occupies). PROOF
RUNS (diagnostic scratch copies only, in /home/boxes/e14run/
probe/jfix/ — the frozen bundle is untouched): the patched
checker (expected = string ink) launched 01:29 UTC on the
existing SegA.mp4 — Run A PID 3129599 (real manifest, expect
J PASS, all else identical to the smoke); Run B PID 3146260
(tampered manifest, E14_04:value text "$41,340,181,000",
expect J FAIL — proves the fixed formula still catches a
genuinely over-long line). Scratch files hash-verified on the
box. Results to be appended here. A RE-RUN SMOKE with
check_render + final_gates clean is required before the full
launch, after the fix lands via the library route.

### 3b. §E photo-motion exception — MOOT (no FAIL exists to release)
check_render §E passed with 0 fails in the smoke — not because
E14_01's camera clears the floor, but because §E only judges
PhotoFull/PhotoCard shots and E14_01's template is
KineticStatement (manifest: camera scaleFrom 1.00, scaleTo
1.022, txFrom −10, txTo −8 — path 0.042 / travel 0.022, below
the 0.14/0.10 floor, as the fix-round record predicted). The
pre-authorised adjudication has no FAIL to release; NO
adjudication is filed. The full render's §E will skip E14_01
the same way. The ruling's rationale (below-floor camera
stands: at the floor the end fill would be 0.772–0.806 vs the
0.75 cap) is preserved in build/scenes/fix-round-record.md as
the record of why the camera stands — the exception is a
not-applicable, not a release.

### 3c. final_gates on the smoke segment — 8 failures, 6 artefacts + flash
(a) "no audio stream" (×2), av_parity, loudnorm, sync_offset:
ARTEFACTS of the smoke — final_gates ran on the raw video-only
segment (driver-smoke runs it on SegA.mp4 before any mux). The
full driver muxes mix.wav with +faststart and no edit list
(render_chunks mux_command), so these are expected clean on the
full film (to be verified at Gate 5). (b) media "moov not before
mdat" + "edit list (elst) present": segment-join container
shape, likewise replaced by the mux step on the full film.
(c) flash: 4 non-exempt flashes within 0.300s, edges [52.967,
53.067, 53.167, 53.267] — REAL signal, mechanism PARTLY
diagnosed, judgement open. The edges sit at the E14_08→E14_09
cut (52.98 s, E14_09 starts frame 1589). The word-reveal
hypothesis is REFUTED: E14_09's wordTimes are all 'at': 0 (the
whole statement appears at once). Frame evidence: the t52.96
vs t53.10 diff shows 32% of the frame changing >25.5 luma,
spread over ALL row bands (19–60%), both directions (14% up,
18% down) — not confined to the statement plate band. The
plausible mechanism is the Ken Burns zoom on the high-contrast
engraved banknote (camera 1.04→1.2 over 2.9 s) sweeping fine
engraving across pixels, plus the statement plate fading in at
the shot head — a smooth slow zoom, not a strobe to a viewer.
The detector's whole-frame area model (Batch 17) counts the
texture sweep as flashes. Whether this is a genuine hazard or a
detector false positive is a JUDGEMENT for the coordinator/
parent — NOT waived here. Precedent noted: E13's film carried
the same final_gates flash-FAIL class (cluster 17.767–18.067 s)
and published under a Gate-5 ruling; the owner closed the F-1
flash topic (no investigation). Per this round's brief, any
non-§E FAIL stops the round: the full film's final_gates will
very likely reproduce this cluster (it is in the video content,
audio-independent), so the flash question must be decided
before the full launch, not after.
DECISION (this round): FULL LAUNCH BLOCKED. No driver-full
launch until (1) the J fix lands via the library route and a
re-run smoke is check_render + final_gates clean, and (2) the
flash cluster is decided. Keep-alive cron and guardian hook
stay armed; the box stays up for the proof runs.

### 3d. J-fix PROOF — both directions proven on the existing SegA.mp4 (2026-12-05 ~02:40 UTC)
Run A (patched checker, real manifest; PID 3129599): overall
PASS, exit 0 — ALL sections A–K PASS, zero failures, zero
incomplete. The E14_04 false positive is gone: the fixed
expected span (string ink 770px) vs rendered 762px = 0.99 ≥ 0.88.
Run B (patched checker, tampered manifest with E14_04:value
text "$41,340,181,000"; PID 3146260): overall FAIL, exit 1 —
ONLY section J fails, with exactly the expected line: rendered
762px of 1115px (< 0.88x). The fixed formula still catches a
genuinely over-long line. Both runs took 4243.3 s (parallel, on
the box). Outcomes pulled locally:
runtime/e14/full-render/probe-outcomes.json (A + B).
CONCLUSION: the fix is proven correct in both directions on the
real smoke film. What remains is the LIBRARY ROUTE (new
version + lab) to land the one-line change in check_render §J,
then a RE-RUN SMOKE (re-render SegA + gates with the landed
checker) must come back clean before driver-full launches.
The episode itself needs NO change — the film is already
correct; only the checker was wrong.
STATE AT HANDOFF: no render processes on the box; keep-alive
cron e14-box-keepalive still armed (it only removes itself on
logs/driver.done — flag to the parent: it will keep touching
the box every 5 min until the full driver runs or it is
removed); guardian hook e14-render-watch armed. Box run dir
holds the smoke artifacts + probe/ scratch (patched checker,
outcomes, probe frames). Nothing further can proceed in this
round until the parent routes the J fix through the library
process and decides the flash cluster (3c).
