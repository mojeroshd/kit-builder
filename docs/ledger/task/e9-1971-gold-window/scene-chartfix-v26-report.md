# E9_12 chart fix attempt on Frozen Format v2.6 — BLOCKED, nothing changed (2026-11-25)

The شورا decision of 2026-11-24 (record:
`runtime/repo-review/shora-20261124-e9-fixes.md`) adopted option (b) as
amended by Duck.ai: re-aim E9_12's SlopeChart endpoints to
**December 1959 → December 1960** (gold $19.5B → $17.8B; claims
$19.4B → $21.0B; title unchanged). This step attempted exactly that,
data-only, following the postfix batch's flow. **The amended endpoints
are not representable in the frozen v2.6 library, and the step stopped
at the manifest build. No artifact changed.**

## What was attempted

1. `spec.py` (runtime build dir): E9_12's chart lines changed to
   GOLD before 19.5 / after 17.8 ("$19.5B"/"$17.8B"), DOLLAR CLAIMS
   before 19.4 / after 21.0 ("$19.4B"/"$21.0B"), beforeLabel "1959",
   afterLabel "1960" — the hero-chart-data.csv Decembers (gold
   19507/17804, claims_total 19428/21027), same one-decimal label
   convention as before. Title, series names, highlight, reveal
   untouched.
2. `build_shotlist.py` rebuilt the shotlist: the diff against the
   previous shotlist proved **exactly one shot changed (E9_12)** and
   only its chart props; pool byte-identical. (Shotlist sha during
   the attempt: `783a09f6…`.)
3. `node tools/build_manifest.mjs` — **MANIFEST FAIL**, exit 1:

   ```
   MANIFEST FAIL: E9_12: SlopeChart before labels collide — spread the values or drop a line
   ```

## Why it fails — the rule is deliberate

`src/layout.mjs` (`buildSlope`, v2.6): *"Label collisions are
unrepresentable: endpoints closer than a label height on either side
fail the layout, they do not overlap."* On each side, the two lines'
endpoint y-positions must be ≥ one label height × 1.05 apart. With
the amended data the value span is 17.8–21.0 (padded 17.54–21.26),
so the 1959 endpoints — gold 19.5 vs claims 19.4, $0.079B apart in
the raw data — land ≈2.7% of the plot height apart, under half the
required separation. The 1960 side (17.8 vs 21.0) is fine; only the
"before" side collides. This is the same representability class as
the postfix batch's blocked yearly-series remedy: the near-equality
of the two series in Dec 1959 is precisely the historical fact the
amended chart was chosen to show, and it is precisely what the
frozen SlopeChart refuses to draw. Working around it (dropping a
line's label, falsifying a value to spread the endpoints, shrinking
the label font) would either break the decision's terms or falsify
data, so no workaround was attempted.

## State after the stop — fully restored, verified by hash

The spec edit was reverted and the runtime shotlist restored;
nothing was re-rendered and no checker ran (there was nothing new
to check). Verified: shotlist `bf1a4e9e…`, manifest `9a261353…`,
pool `4a925882…`, samples file `1fc761ff…` — all identical to the
postfix batch's record. Before/after evidence dir
`runtime/e9/postfix-evidence/chart/` holds the pre-attempt E9_12
stills and the full before-hash list. **scene_sample remains
REVIEW-READY-ON-V2.6-POSTFIX, NOT SEALED**, with defect 3 (E9_12)
still open.

## Material for the coordinator's next decision (not taken here)

Every two-point span the frozen SlopeChart CAN draw was measured
against the transcribed Decembers (drawn crossing = straight-line
interpolation of the endpoint gaps, claims-minus-gold):

- Any span **starting 1959** collides on the before side (gap
  $0.079B) — including 1959→1961.
- Spans **ending 1960**: start 1949 draws ≈1958.3 (the original
  proposal (b)); the closest representable spans, **1957→1960 and
  1958→1960, draw ≈1959.1** — about a year before the true window,
  vs ≈1956 for the current 1949→1970 chart.
- Spans **ending 1961**: 1957→1961 and 1958→1961 draw ≈1959.2; all
  others ≈1957.7–1958.7.

So within the frozen template the choice is between a drawn
crossing of ≈1959.1 (short late-1950s span) and ≈1958.3 (1949→1960,
the unamended (b) two of three council voters also accepted) — or a
library change to SlopeChart label placement (e.g. staggered labels
for close endpoints), which is a template change for شورا, not a
data fix.
