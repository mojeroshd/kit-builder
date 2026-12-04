# E14 bands plan — DocPage highlight-band measurement verdicts

The frozen line measurer (TOOLCHAIN/FROZEN_FORMAT_V1/tools/
measure_text_block.py) was run on every DocPage candidate before the
spec was written. Verdicts:

- doc-sherman-act (S19) — REFUSED: "aligned ink forms 7 substantial
  columns across persistent gutters — an aligned form/table has no
  single text block" (the Statutes at Large page's marginalia read as
  columns). Ships framed, unbanded, band_none with the measurer
  reason.
- doc-cleveland-message-1893 (S28) — measured block declared PARTIAL:
  "ink touches the region edge (bottom, left)... the block must not
  bind bands" (the Richardson page's text runs to the scan's left
  edge; the page itself is complete — viewed: printed p. 493, the
  $147,000,000 / $54,000,000 / $49,000,000 passage is whole). Ships
  framed, unbanded, band_none with the measurer reason.
- doc-repeal (S57) — the measurer's returned block is confined to a
  thin band at the page head (16 "lines" at pitch 0.0029 — the
  engrossed title block, not the statute's text body): no trustworthy
  line inventory exists for the spoken passage. Ships framed,
  unbanded, band_none with the measurer reason.
- doc-gold-standard-act (S73) — REFUSED: "aligned ink forms 4
  substantial columns across persistent gutters". Ships framed,
  unbanded, band_none with the measurer reason.

Result: no derived bands in E14. Every other document asset ships as
a statement/chart backdrop or a framed page under the standard
band_none declaration ("document shown as texture under the
episode's own typography; no specific printed line of it is spoken"),
applied by the builder. The four DocPages carry the measurer-specific
band_none texts recorded in spec.py (BAND_NONE_MEASURER).
