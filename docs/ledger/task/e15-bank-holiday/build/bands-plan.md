# E15 bands plan — DocPage highlight-band measurement verdicts

The frozen line measurer (TOOLCHAIN/FROZEN_FORMAT_V1/tools/
measure_text_block.py) was run on both read-passage candidates
before the spec was finalised. Verdicts:

- doc-twea-5b (S15, the §5(b) page, 40 Stat. 415) — the
  whole-page measurement returns a block confined to the page
  head (13 "lines" over y 0.130–0.286 of the scan — the
  running head and section opening, not the §5(b) paragraph's
  own inventory), with ink touching every region edge; the
  --passage derivation refuses: "INCOMPLETE: the passage names
  a figure-class line — a highlight band covers printed lines;
  choose a presentation from the approved set (v2.11,
  Class I)". No trustworthy line inventory exists for the
  spoken passage. Ships framed, unbanded, band_none with the
  measurer reason (BAND_NONE_MEASURER).
- doc-stat-48-11n (S82, the §11(n) page, 48 Stat. 2) — the
  whole-page measurement returns a single-line block
  (y 0.520–0.666) with ink touching the top, bottom and right
  region edges: the Statutes page's two-column-plus-marginalia
  form gives the measurer no single text block to inventory.
  No band can be grounded. Ships framed, unbanded, band_none
  with the measurer reason (BAND_NONE_MEASURER).

Result: no derived bands in E15 (the E14 position exactly).
Every other document asset ships as a statement/chart
backdrop or a framed page under the standard band_none
declaration applied by the builder.
