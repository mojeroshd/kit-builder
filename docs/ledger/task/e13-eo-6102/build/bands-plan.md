# E13 — highlight bands plan

Rule (owner, E11 catch; D7): where the narration speaks a document's
own printed words, the shot carries ONE clean band, slightly larger
than the text with margin on every side, drawing on over the spoken
line, body text only. Bands are DERIVED by the frozen measurer
(measure_text_block.py --passage) from the pool text_block's whole-page
line inventory — never authored. Passage line indices below were read
off annotated line maps (build/make_line_maps.py) viewed by the
coordinator; the printed text of each passage is quoted from the page.

## Banded shots (3)

| Shot | Asset | Lines | Printed passage |
|---|---|---|---|
| S01 (cue 001) | doc-eo6102-p1 | 29–33 | "Section 2. All persons are hereby required to deliver on or before May 1, 1933, to a Federal reserve bank or a branch or agency thereof or to any member bank of the Federal Reserve System all gold coin, gold bullion and gold certificates now owned by them or coming into their ownership on or before April 28, 1933, except the following:" |
| S04 (cue 004) | doc-eo6102-p3 | 10–15 | "Section 9. Whoever willfully violates any provision of this Executive Order or of these regulations or of any rule, regulation or license issued thereunder may be fined not more than $10,000, or, if a natural person, may be imprisoned for not more than ten years, or both; and any officer, director, or agent of any corporation who knowingly participates in any such violation may be punished by a like fine, imprisonment, or both." |
| S15 (cue 024) | doc-eo6102-p2 | 9–12 | "Section 4. Upon receipt of gold coin, gold bullion or gold certificates delivered to it in accordance with Sections 2 or 3, the Federal reserve bank or member bank will pay therefor an equivalent amount of any other form of coin or currency coined or issued under the laws of the United States." |

Banded DocPage moves: push-in or pan-zoom only (a banded pan-v derives
its travel from the band alone and a short/centred band fails the 12%
minimum travel — E12 lesson). S01 push-in; S04 pan-zoom; S15 push-in
(neighbours checked in spec.py).

## Not banded — every other DocPage, with the reason

- **doc-eba-p1** (S11) — the frozen measurer merges this DJVU statute
  page's entire Title I block (§1 + the §2 amendment) into ONE
  inventory box (box 22, y 0.514–0.840 of 35 boxes), so the spoken
  §5(b) lines cannot be named as a passage. Framed page presentation
  (E12 BAND_NONE_PASSAGE class).
- **doc-gra-vesting** (S19) — govinfo Statutes-at-Large scan: the
  measurer's line inventory explodes (1,618 line boxes on a ~55-line
  page; a body-column region re-measure still yields 1,477). No
  grounded passage exists. Framed page (E12's Federal Reserve Act
  precedent: statute pages ship unbanded).
- **doc-res-clause** (S33) — same govinfo scan class (1,807 boxes).
  Framed page.
- **doc-campbell-holding** (S25) — two-column Federal Supplement
  page: the whole-page inventory is partial (left edge sliced) and
  column-scoped re-measures stay partial (L 12 lines / R 40 lines,
  both flagged). The passage cannot be grounded without a band
  spanning merged columns. Framed page; the DocPage focus centres
  the passage block.
- **doc-bulletin-review** (S07), **doc-frbny-gold-moves** (S28) —
  report prose pages shown as the subject document; the spoken
  content is the page's narrative/figures as a whole, not one
  quotable passage; the measurer's inventory on the Bulletin scan
  also explodes (1,006 boxes). Framed pages.
- **doc-campbell-facts** (S22), **doc-campbell-letter** (S23),
  **doc-baraban** (S47), **doc-ruffino** (S48), **doc-uebersee**
  (S39), **doc-perry** (S35) — case pages/crops shown as evidence;
  the narration paraphrases their content rather than quoting a
  passage, and the case.law scans' inventories are partial on these
  pages (redaction boxes). Framed pages/crops.
- All KineticStatement-over-document shots (S10, S20, S24, S26, S32,
  S34, S36, S38, S43, S46, S49, S57) — typography shots by design;
  the builder attaches the standard band_none declaration ("document
  shown as texture under the episode's own typography; no specific
  printed line of it is spoken").

## Text-block measurements on file

scenes/textblocks/<asset>.json for all 34 document assets (frozen
measure_text_block.py, whole page). The pool carries text_block only
for the three banded assets (E12 gen_pool pattern); the rest are
working-layer evidence for the verdicts above.
