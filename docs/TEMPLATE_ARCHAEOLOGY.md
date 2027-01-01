> Historical record: a read-only archaeology of templates as of 2027-01-01; active rules are in docs/RULES.md.

# Template archaeology (owner order 2027-01-01)

Read-only dig through the whole history of `mojeroshd/kit-builder` — every
branch, every tag (`archive/e19-sealed` … `archive/e37-sealed`,
`archive/branch-episode-*`, `archive/pre-*`, `lib-2.12` … `lib-2.22`,
`goldens-v1`, …) and `episode/e38-ftx` — for Remotion visual templates
that were removed, archived, or are unused on current main.

Method: `git log --all --stat`, `git log --all --diff-filter=D --name-only`
(the only Remotion sources ever committed are
`TOOLCHAIN/FROZEN_FORMAT_V1/src/templates.tsx` and its `.mjs` engines — no
other `.tsx`/`.jsx` exists in any ref; the one deleted engine file is
`src/scene-as-event.mjs`), the `TEMPLATES` record of `templates.tsx` at each
of its 55 revisions (no name was ever removed from it), `git log -S` over
`src/` and `tools/validate_shotlist.py` for component and template names, and
the template counts of every ledger shotlist
(`docs/ledger/task/*/shotlist.json`) in the first ref that holds it.

Judged against Tier-1 YouTube documentary work (LEMMiNO / Vox / ColdFusion):
motion, typography, information design, and whether the device is generic.
Owner decisions applied: **S06** (no AI-generated real people, places or
documents), **S23** (documents are a typeset QuoteCard with an excerpt; no
atmosphere images), no generic metaphors.

## Findings

| # | Template / component | Path | Added | Removed / status on main | Episodes that used it | Tier-1 judgement (motion · type · info design · generic?) | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | BarChart | `src/templates.tsx` (ChartShot) + `layout.mjs` buildBarChart | ee9ed4c9 (2026-11-21, Remocn port) | Banned from E13 by 40d882c0 (2026-12-03, `validator.barchart_ban_superseded`); still registered | E8, E11, E12; also E24, E25, E26 sealed packets carry 3 each despite the ban (archive/e24–e26-sealed — recorded, sealed, not re-judged) | Flat full-rectangle slabs that fade in; adequate labels; one comparison per slab; generic spreadsheet look. NumberCard2 `compare` bars now does this job with motion. | DISCARD |
| 2 | LineChart | `templates.tsx` + `layout.mjs` | ee9ed4c9 (2026-11-21) | Registered, unused since E11 (AnimatedLineChart, 40d882c0, draws the line on) | E8, E11 | Static polyline, no draw-on, small tick type; superseded by the animated line. Generic. | DISCARD |
| 3 | MoneyFlow (original) | `templates.tsx` | ee9ed4c9 (2026-11-21) | Superseded by MoneyFlow2 from E14 (af3218c2, 2026-12-04; `SUPERSEDED_TEMPLATES`) | E8, lab-screen | Successor fixes its plate/label defects; nothing the original does better. | DISCARD |
| 4 | DualLineChart (original) | `templates.tsx` | 05151004 (2026-11-25) | Superseded by DualLineChart2 from E14 (81d4578a, 2026-12-04) | lab-screen only | Same as above. | DISCARD |
| 5 | TimelineChart (original) | `templates.tsx` | ee9ed4c9 (2026-11-21) | Superseded by TimelineChart2 from E14 (72f50558, 2026-12-04) | lab-screen only | Same as above. | DISCARD |
| 6 | ShareDonut (original) | `templates.tsx` | ee9ed4c9 (2026-11-21) | Superseded by ShareDonut2 from E14 (1eca5412, 2026-12-04) | lab-screen only | Same as above. | DISCARD |
| 7 | UnitGrid (original) | `templates.tsx` | ee9ed4c9 (2026-11-21) | Superseded by UnitGrid2 from E14 (e5a87063, 2026-12-04) | lab-screen only | Same as above. | DISCARD |
| 8 | SlopeChart (original) | `templates.tsx` | ee9ed4c9 (2026-11-21) | Superseded by SlopeChart2 from E14 (987fa6e3, 2026-12-04) | lab-screen only | Same as above. | DISCARD |
| 9 | TimeBreakdown (original) | `templates.tsx` | ee9ed4c9 (2026-11-21) | Superseded by TimeBreakdown2 from E14 (bf23e256, 2026-12-04) | lab-screen only | Same as above. | DISCARD |
| 10 | WaterfallChart (original) | `templates.tsx` | ee9ed4c9 (2026-11-21) | Superseded by WaterfallChart2 from E14 (58fb71fa, 2026-12-04) | lab-screen only | Same as above. | DISCARD |
| 11 | TimeBreakdown2 | `templates.tsx` | bf23e256 (2026-12-04) | Registered and allowed, **never used by any episode** | none | Stacked horizontal time bars with zero markers; competent but one more quantitative chart in a format now capped for chart fatigue (≤25%). Generic. | DISCARD |
| 12 | NumberCard (original) | `templates.tsx` | 1e838b45 (2026-11-21) | Registered; every episode since E14 uses NumberCard2 (cd883ce9, 2026-12-04, same card) | E8, E11, E12, E13, E14 | The successor is the same card with the order fix; nothing to recover. | DISCARD |
| 13 | **MapShot** (+ MapLayer) | `templates.tsx` MapShot/MapLayer + `layout.mjs` case 'MapShot' | 1e838b45 (2026-11-21); route moved into map space 2026-11-22…12-06 (682bad8d…118b0e57) | Registered, **unused since E34** (no rule removed it) | E8, E12, E13, E14, E15, E16, E22, E23, E29, E30, E31, E32, E34 | The idea is a Tier-1 staple — a located event with a drawn route (Vox, LEMMiNO). The execution is dated: an antique RASTER map backdrop that must be found and licensed per episode, a travelling-coin motif, one small label, no camera logic beyond the backdrop drift. | **REVIVE** → `LocatorMap` (vector Natural Earth geography, typeset labels, baked-spring push, great-circle route) |
| 14 | DocPage (annotated full-page document, band highlight, camera moves) | `templates.tsx` DocPage + `layout.mjs` case 'DocPage' | 1e838b45 (2026-11-21); band draw-on / camera variety to 2026-12-07 | Refused from E38 by the S23 document quote format (2bef0aea, 2026-12-30: "QuoteCard scan_chip, no DocPage") | E8, E11–E19, E22, E23, E24, E26, E28–E37 | Its band came from measured page ink (better than typed boxes), but a scan at reading size is exactly what the owner retired (S23). | DISCARD |
| 15 | DiagramLift (DocPage document-to-diagram lift) | `templates.tsx` DiagramLift | aacec428 (2026-12-13) | On main, reachable only through DocPage; no ledger shotlist carries a lift | none | Rides a retired host; the diagram grammar itself lives on in KineticStatement hero diagrams. | DISCARD |
| 16 | ScanChip (QuoteCard `props.scan_chip`) | `templates.tsx` ScanChip + `layout.mjs` | 2bef0aea (2026-12-30) | Retired from E38 by b46382a0 (2026-12-31, readable excerpt) | none | A thumbnail that is unreadable by design; provenance without information. | DISCARD |
| 17 | ExcerptPanel raw highlight (QuoteCard `props.excerpt.highlight`) | `templates.tsx` ExcerptPanel + `layout.mjs` excerptGeometry | b46382a0 (2026-12-31) | **Replaced in this PR** by the text-locked highlight (the raw box is refused) | E38 (E38_24, _27, _32, _40, _45) | Hand-typed fractional boxes: E38_27 copied E38_24's y/h after its crop moved, so at 02:49 the gold box sat on blank whitespace. | DISCARD (the raw box; the panel stays, text-locked) |
| 18 | scene-as-event motion layer (document-to-diagram, 2.5D parallax, animated SVG icons, number comparison, camera/transitions, overlap audit) | `src/scene-as-event.mjs` (1135 lines) | b61ac0a1 (2026-12-13) | Deleted by 1203a062 (2026-12-14: "orphan planning layer, zero render imports; live engine is events.mjs") | none (never rendered) | Parallel machinery beside the live engine; every renderable idea (diagram, compare, parallax, camera_path) already lives in `events.mjs`/`layout.mjs`. | DISCARD |
| 19 | Floating icons (`props.icons`, decorative IconEl) | `templates.tsx` IconEl + `layout.mjs` | b61ac0a1 / aacec428 (2026-12-13) | Deleted by 5ae7bdf8 (2026-12-14); `props.icons` now throws (icons inside a diagram node stay legal) | none found in any ledger shotlist | Generic metaphor — the owner's decorative ban. | DISCARD |
| 20 | PhotoSplit | named in `VISUAL_PHOTO_TEMPLATES` (`tools/validate_shotlist.py`) | b7b22afa (2026-12-30) | **Never implemented** — no component, no layout case; an allowlisted name with nothing behind it | none | A two-photo split raises the photo share (40% cap) and the archival reuse (cap 2); ColdFusion uses it sparingly. | DISCARD |
| 21 | StatCallout | named in `VISUAL_NONPHOTO_TEMPLATES` | b7b22afa (2026-12-30) | **Never implemented** | none | Duplicates NumberCard2. | DISCARD |
| 22 | Dossier, email card, tweet card, headline card, standalone flow-diagram template, annotated-document overlay distinct from DocPage | — | never (0 commits matching in `src/` or the validator, any ref) | never existed | none | Nothing to revive. A tweet, headline or email is a document: under S23 it is a typeset QuoteCard excerpt with its quoted substring, not a new card. Flows are MoneyFlow2 and KineticStatement diagrams (live). | — (none existed) |

Live on main and out of scope (used by E38 or still current): AnimatedLineChart,
AreaCompare, DualLineChart2, EndCard, HeroObject, KineticStatement (incl. hero
diagrams), MoneyFlow2, NumberCard2, PhotoCard, PhotoFull, QuoteCard,
ShareDonut2, SlopeChart2, TimelineChart2, UnitGrid2, WaterfallChart2.

## What was revived

- **MapShot → `LocatorMap`** in `TOOLCHAIN/FROZEN_FORMAT_V1/src/templates/storytelling/`:
  real Natural Earth country geometry (world-atlas 110m, public domain; already
  a pinned dependency of the bootstrap tree) instead of a raster scan, so the
  place is real by construction (S06); typeset Playfair labels at the 36 px
  essential-text floor on frosted plates; one baked-spring camera push that lands
  and holds; places pop in one at a time; the route draws on as great-circle arcs
  with the channel's dark-cased gold line; credit bottom-left. It was a
  storytelling-registry component, never a shotlist template. **Retired
  2027-01-01** (owner order): the registered shot template
  `MapLocationZoom` (embedded Natural Earth 1:110m vector geography, no
  geography package, a camera that flies and zooms between 1..3 stops) is
  now the ONE canonical locator / zoom map of the storytelling family;
  `LocatorMap.tsx` and its registry line are removed, and `MapShot` itself
  stays registered, untouched, for sealed episodes.

Everything else is DISCARD: the originals have live successors, the
document devices are superseded by S23, the icon and scene-as-event work is
the owner's decorative ban or parallel machinery, and two allowlist names
(PhotoSplit, StatCallout) never had an implementation.
