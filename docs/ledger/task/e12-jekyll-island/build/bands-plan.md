# E12 Gate 4 — highlight bands: decisions (2026-12-01)

Owner's E11 catch: document highlights missing. E12's pool shipped
with 0 text_blocks, so no DocPage could carry a band. This pass
measures the pages, names the spoken passage on each page that
carries one, and lets the frozen measurer derive the band
(v2.11 Class I: props.passage names inventory lines;
props.band_derived is produced by tools/measure_text_block.py
--passage and re-derived exactly by the validator).

Method: whole-page measurement of all 42 document assets
(38 measured, 4 refused — see below); per-page annotated line
maps (textblocks/annotated/) viewed by the coordinator; the
passage is the printed lines the shot's narration states.

## Banded shots (14)

| shot | asset | passage | printed text (spoken content) |
|---|---|---|---|
| E12_20 | doc-plan-outline | [3,9] | charter: fiscal agent, ~$300M, 50 years, Washington |
| E12_21 | doc-plan-deposits | [19,22] | §35 sole depositors |
| E12_22 | doc-plan-capital | [7,9] | §1: 20 per cent of capital (≈300 millions) |
| E12_23 | doc-plan-membership | [26,33] | §60 state banks/trust companies admitted on same conditions |
| E12_24 | doc-plan-shares | [2,4] | §3 tail: owned only by the subscribing bank |
| E12_26 | doc-plan-rediscount | [4,14] | §38 real-commerce paper, not for carrying stocks, ≤28 days |
| E12_27 | doc-plan-rate | [7,10] | §41 uniform rate throughout the United States |
| E12_28 | doc-plan-notes | [32,36] | §66 one-year offer, not less than par and accrued interest |
| E12_29 | doc-plan-cover | [20,24] | §68 one-third gold/lawful-money cover, rest paper or US obligations |
| E12_30 | doc-plan-reserve | [22,27] | §55 fifty per cent reserve against demand liabilities |
| E12_31 | doc-plan-reserve-tax | [12,19] | §55 tax: 1½% p.a. per 2½% shortfall or fraction |
| E12_38 | doc-plan-archive-vote | [8,11] | votes weighted by shares held |
| E12_40 | doc-plan-governor-exec | [12,15] | §24 governor: President from board's list; removal ⅔ for cause |
| E12_60 | doc-plan-notes2 | [2,12] | §70 tail + §71: redeemable in lawful money; receivable for US dues |

## Not banded — reasons

- E12_16 doc-av-sum ("a sum sufficient"): the measurer's
  whole-page inventory of this photographed statute page
  fragments (1,111 boxes over 163 rows, incl. a full-height
  artefact box) — no passage can be grounded. Framed page
  region stands (approved fallback, E11 precedent).
- E12_37 doc-plan-archive-branch: the spoken count (fifteen of
  forty-five through the branch boards) is stated in §8, which
  is not on this crop; the crop prints branch-election
  mechanics only. No band rather than a band on text that does
  not state the spoken claim.
- E12_66 doc-fedact-dividend, E12_67 doc-fedact-board,
  E12_69 doc-fedact-notes: the measurer REFUSES the
  Statutes-at-Large pages (marginalia reads as multiple
  columns across gutters), so no whole-page inventory exists
  and no band can be derived under the frozen rules.
- E12_48 doc-platform-1912, E12_72 doc-forbes-1916,
  E12_73 doc-stephenson: BAND_NONE_PASSAGE by design — the
  measurer merges these letterpress/newspaper scans' rows
  (lab F-MEASURE-1 precedent).
- All other DocPages: texture by design — the narration does
  not read specific printed lines from them; the builder's
  standard band_none declaration stands.
- doc-plan-ledger-crop3 (KSW backing, not a DocPage): measurer
  refused (table columns); no band mechanism applies to KSW.

## Outcome

## Outcome (2026-12-01)

- Wiring landed as planned: gen_pool_src.py attaches the recorded
  whole-page text_block for the 14 banded assets (region and
  source-hash asserted at generation); spec docpage()/DP() carry
  `passage=(first, last)`; build_shotlist.py derives
  props.band_derived by running the frozen measurer's --passage
  mode per shot and embedding its record verbatim (a failed
  derivation fails the build); the auto band_none now skips
  banded shots.
- VALIDATOR PASS on the rebuilt shotlist (79 shots, 89 cues,
  78 assets, text fidelity 0 differences) — the validator
  re-derived all 14 bands from the bound pages and matched them.
- Move consequences (all recorded in spec.py's design note):
  a banded pan-v derives its travel from the band alone (focus
  and zoom overrides change nothing — E12_30 failed at exactly
  9.62% twice), and a short or centred band falls under the 12%
  minimum travel, so the four banded pan-v shots changed move
  (E12_21, E12_26 → push-in; E12_40 → pan-zoom, with E12_45
  jan2 → pan-v to keep the DocPage sequence move-distinct);
  pull-out is closed to portrait pages entirely (the layout's
  full view of a portrait page is ~27%W / 77%H, under the 85%
  floor), so E12_30 takes push-in and E12_31 takes pan-zoom —
  the reserve/tax pair stays move-distinct.
- Stills: 237/237 on disk. All 14 banded final stills viewed by
  the coordinator: every band sits exactly on the spoken
  passage's printed lines and contains the text fully. Where a
  spoken sentence ends mid-line, the band covers that whole
  printed line (line-granular derivation — the sentence's end
  shares the line with the next sentence's opening words);
  noted on E12_21, E12_24, E12_28, E12_29, E12_38, E12_40 —
  inherent to the frozen mechanism, not a placement error.
