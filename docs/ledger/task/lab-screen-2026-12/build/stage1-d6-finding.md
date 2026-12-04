# Stage 1 — D6 staleness finding (STOP, for ruling)

Recorded 2026-12-03 after CI run 47232923305 on main went red
at the ledger self-check (59 checks, 2 failures, 1 waived):
E11 and E12, stage `scene_sample`.

## What happened

Stage 0+1 landed on main (51ad20c, 2752812, 9238edf). The
ledger self-check then failed the E11/E12 `scene_sample`
stages. Local reproduction
(`scripts/episode_state.py check … scene_sample`):

```
BLOCKED: … D6 is BLOCKED: gate code changed since the
preflight ran (still_preflight.py) — the receipt is stale;
re-run the preflight …; D6 is BLOCKED: the gate config
(limits.json) changed since the preflight ran …
```

On the pre-landing tree (6e274e9) the same check passes as
WAIVED under register row W7.

## Root cause (verified in the checker source)

- The D6 register-waiver path
  (`TOOLCHAIN/SYSTEM/scripts/python/episode_state.py`,
  `_d6_staleness_binding` / `_d6_staleness_surface_ok` /
  `_d6_waive_staleness`) can waive staleness ONLY inside a
  fixed four-file surface: `validate_shotlist.py`,
  `build_stills_pack.py`, `layout.mjs`, `limits.json`
  (`D6_STALENESS_FILE_PATHS`). A row binding any other path
  is inert, and the surface check additionally requires
  EVERY other receipt-bound tool to still match disk.
- Stage 1's A6 implementation edited
  `tools/still_preflight.py` (the pre-layout face stage) —
  a receipt-bound tool OUTSIDE the four-file surface. Its
  staleness is therefore unwaivable by construction, and it
  also poisons the surface check for any W9-style row.
- The limits.json staleness in the same message is W7's
  (pre-existing, waivable); validate_shotlist.py and
  layout.mjs changes from Stage 1 ARE inside the waivable
  surface. still_preflight.py is the sole blocker.
- Re-running the preflights is not an option: E11/E12 are
  published and sealed; a new preflight would not match the
  sealed records. Published episodes are not rebuilt.

## Options (parent / شورا ruling needed)

(a) **Extend the D6 machinery**: add still_preflight.py to
    the staleness surface in episode_state.py (+ its test
    fixtures, which bind the four-file set exactly, + a W9
    row covering the full new surface for E11/E12). This
    changes the waiver machinery's shape — the W7 path was
    itself built by شورا ruling (2026-12-03) — and W7's row
    would need migration (its files set must equal the new
    surface or it goes inert; its records are the same
    E11/E12 scene_sample stages, so a combined W9 could
    supersede it). Outside the C35 exception's seven files.
(b) **Move A6 out of still_preflight.py**: impossible
    without touching still_preflight.py — the stage must run
    inside the preflight to bind face-records into the
    record. A new sibling tool still needs the call wired in.
(c) **Revert A6's still_preflight.py edit** (keep the rest
    of Stage 1; the face-stage code + tests stay in the tree
    as a standalone tool, unwired) and defer A6's wiring to
    the same ruling that extends the machinery. Main's CI
    goes green again (with a W9 row for the validate/layout
    surface, or by also reverting those — they are inside
    the waivable surface, so a W9 row suffices for them).

Recommendation: (a) with a شورا ruling, because A6 is a
design-mandated stage and (c) leaves it permanently
unwired; but the machinery extension is governance-heavy
and must not be done on this build's authority. Until the
ruling, main's ledger self-check stays red on exactly these
two findings — recorded here, not hidden.

## State at recording

- main @ 9238edf (Stages 0+1 landed), CI 47232923305 red on
  the two findings above only; every other job green
  (receipt-verify ✓, edge-grid ✓).
- Branch task/lab-fix-build @ af3218c + this record:
  MoneyFlow2 (af3218c) and DualLineChart2 (uncommitted at
  recording time) are NOT landed and wait for the ruling —
  both touch only waivable-surface files, so the ruling
  covers them too.
