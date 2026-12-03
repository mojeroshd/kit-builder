# E13 Gate 5 — full-film check_render: one additional FAIL (2026-12-03)

The full film's check_render returned 27 gate outcomes, 9 FAILs: the
smoke's 8 (analysed in smoke-adjudication.md — 7 proven false
positives + the E13_07 design conflict) plus one new item:

## docpage content floor E13_22 — MARGINAL metric miss on a dense page (frame-verified)

"docpage content floor E13_22: landed page is near-blank (ink
fraction 0.018 < 0.02) at frame 883 — wrong crop, blank leaf or
washed-out scan (format v2.0)".

E13_22 is the Gold Reserve Act statutes page (48 Stat. 337), a
push-in to z=1.83 centred (960, 496.8). The accused frame (SegB-local
883) was extracted from the box's rendered SegB.mp4 and viewed by the
render subagent (kept at runtime/e13/full-render/frames/
e13-22-883.jpg): the landed page is DENSE — Chapters 5–6 of the
statutes fill the frame, and the Gold Reserve Act's own §2 ("all
right, title, and interest... of every Federal Reserve bank... in and
to any and all gold coin and gold bullion shall pass to and are
hereby vested in the United States") is legible in the shot. It is
not a blank leaf, not a wrong crop, and not washed out; the page is
the evidence the shot exists to show. A neighbouring frame (SegB
700, the preceding trucks PhotoCard) was also pulled for orientation.

Read: the ink-fraction metric reads 0.018 against a 0.02 floor — a
10% marginal miss, most plausibly threshold/window sensitivity on a
small-type statutes page under the series grade (the checker's ink
definition is stricter than visual density). This is NOT numerically
proven false like the doc_zoom/highlight classes; it is an
adjudication candidate on frame evidence: the coordinator can accept
it as a marginal false positive (the page demonstrably carries its
text), or order a shot rework (a tighter landing crop raises measured
ink) as a Gate 4 change. The render subagent's read: the frame
evidence contradicts the checker's "near-blank" characterisation;
the defect, if any, is in the metric's margin, not in the film.
