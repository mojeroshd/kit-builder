# E9 — Owner decision, 2026-11-25: ship AS-IS; band-fit class fixed at the root in v2.7

The owner watched the private upload of the sealed full render
(`e9-full-v2.mp4`, sha256 `ce8c0eba…`, YouTube video `hnH-hPPhCIE`)
and caught two highlight band-fit items himself, with screenshots:

1. **EO 11615 shot (~7:35):** the gold highlight band is narrower
   than the document's text column — its left and right borders cut
   through the first/last characters of most lines. Verified by the
   coordinator on extracted frames + 2× edge zooms.
2. **BMS Table 14.1 shot (~2:08):** the band's bottom border sits far
   below the last footnote line, enclosing a large empty strip of
   blank page. Verified the same way.

**Owner ruling (2026-11-25, verbatim in substance):** do not change
the video — publish E9 as it is; solve the problem at the root so it
never recurs in later episodes («نمیخواد ویدیو رو تغییر بدی. همین
طوری منتشرش می‌کنیم ولی از ریشه مسئله رو حل کن که برای ویدیوهای
بعدی دیگه تکرار نشه»).

Consequences, recorded:

- **E9 ships AS-IS.** No re-render, no fix2. A fix2 agent that had
  been started was stopped on this order before touching any data —
  verified after the fact: worktree git status clean, no commits,
  and the production data files hash exactly to the sealed corrected
  state (shotlist `d997c73b…`, pool `1f39bdf4…`, manifest
  `c62a1916…`, all in `runtime/e9/frozen/`, mtimes predate the fix2
  window). final_package part 2 proceeds on the v2 artifact.
- **The class is fixed at the root in the v2.7 build:** a data-level
  band-fit gate (declared band rect vs the asset's measured text
  block; character slicing on any side fails closed, blank overshoot
  beyond a small declared margin fails closed) plus band-completion
  edge-crop stills in the preflight, so the fit is visually verified
  per episode. The item was sent to the running v2.7 build agent on
  2026-11-25.
- **ADJ-E9-D11 is overruled for the future.** That adjudication had
  accepted the Table 14.1 band geometry (blank-margin strip) at
  scene stage; the owner's viewing overrules it as a precedent.
  The sealed E9 records stand as history — nothing already sealed
  is edited; E9 itself stands as published under this decision.

Recorded by the final_package part-2 agent, 2026-11-25. New file;
no sealed artifact or record was modified.
