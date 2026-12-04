# شورا — Episode 11 Gate 5: how to dispose of 5 gate FAILs on a finished film

## Context (settled, do not reopen)
- Time And Ledger production library is FROZEN (v2.11). Changes only for
  viewer-visible escapes in shipped episodes, fixed by removing a freedom.
- Episode 11's full render ran on a rented box. The film is complete and
  hash-verified: 17,966/17,966 frames, 598.87 s, loudness −14.93 LUFS,
  sync perfect (worst lag 0.0000 s), no black frames, no silence gaps.
- The render's own gates FAILED on 5 items (below). A record carrying FAIL
  outcomes cannot seal. Precedent: at Gate 4, a شورا-approved, registered,
  expiring, episode-only waiver (W4, rule D15) let a stage seal despite a
  numeric cap breach, because the breach was not a viewer defect.
- The owner has ruled the flashing-light topic unimportant and closed it;
  the F-1 شورا (4–2, option B) already decided that episodes' flash verdicts
  rest on the coordinator's independent scan + frame adjudication, not on
  the frozen checker alone.

## The 5 FAILs, with the coordinator's frame-verified adjudication

check_render (probes the rendered segments):
1. E11_14 "doc zoom centre is not the document centre" — the landing frame
   was viewed: a dense, fully legible Gold Certificates table, highlight
   band on the narrated row, well composed. The check measures a geometric
   offset against the full page's centre; invisible to a viewer.
2. E11_49 — same check, same class: contract page ("Fifth" clause), legible,
   clean framing. Invisible to a viewer.
3. E11_01 "landed page near-blank, ink 0.017 < 0.02 at frame 84" — the frame
   (t=2.8 s, mid camera move) was viewed: the participations ledger page,
   dense handwriting incl. the $31,157,700 total and "Closed". NOT blank.
   The checker's stated cause ("wrong crop, blank leaf") is wrong on the
   evidence; the miss is marginal (0.017 vs 0.02) on a mid-move frame.
   Note: re-rendering cannot change any of items 1–3 — the render is
   deterministic from the sealed Gate 4 spec, whose stills passed cold
   review; the same frames would fail the same checks again. Fixing them
   "for real" means redesigning 3 shots' camera treatments and re-running
   Gate 4 + the full render.

final_gates (probes the assembled film):
4. media: average video bitrate 7,944 kbps vs the spec floor of 8,000
   (0.7% under). A REAL numeric miss, though visually nil. Fix routes:
   (a) re-encode the assembled film at a higher target (~10 Mbps) and
   re-run ALL of final_gates on the new file on the box (~1.6 h, mostly
   the flash leg) — content identical, encoding denser, every gate
   re-proven on the actual deliverable; (b) full re-render at higher
   bitrate settings (~7 h box time, all gates re-run); (c) waiver.
5. flash (frozen checker): "4 flashes within 0.300 s" at t≈28.4 s, the
   first half-second of a DocPage shot (camera settling into its zoom).
   The coordinator's independent scan does NOT flag this spot. Frames show
   a document mid-zoom with its highlight drawing on — luminance steps
   from the camera move, not flashing.
   The coordinator's scan instead flagged 3 windows elsewhere, first at
   t=510.23 s — frame-verified as an ordinary dissolve between two
   statement shots (dark text plate fades out over one page, fades in
   over the next photo; the plate band's dark→light→dark reads as a
   zigzag to a cell detector). Not strobing.
   Net: neither checker's FAIL corresponds to actual flashing; the film
   contains no strobing by frame evidence.

## The decision asked
Choose ONE disposition for Gate 5:
- **A — Seal with adjudication + one real fix.** Register an episode-only,
  expiring waiver covering items 1–3 and 5 (each with the frame evidence
  above recorded in the episode packet); fix item 4 by route (a)
  (re-encode + full final_gates re-run on the box; if any leg then fails,
  stop and report). Then record full_render, final check, upload private.
- **B — Redesign and re-render.** Reopen Gate 4 for the 3 shots, redesign
  their camera treatments, re-review, re-render the whole film at a
  higher bitrate. Cost: days; the library stays frozen (episode-level
  changes only).
- **C — Waivers only.** Waive all 5 including the bitrate floor, seal
  as-is. Cheapest; leaves a real spec miss in the shipped master.

State your choice, any conditions, and one line of reasoning. If you
believe an adjudication above is wrong, say which and what evidence
would change it.
