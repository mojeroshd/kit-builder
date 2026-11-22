# Task ledger — skills batch 2026-11-22

Goal: build the ten adopted skills from survey reports F and G (owner approval
2026-11-22: «۱۰ تا رو هر جور خودت صلاح میدونی استفاده کنیم اگر واقعا نیازه.
اگر مواردی هم باید خودت بسازی، بساز»), the three custom skills with no upstream
(cold-review, lesson-retrieval, channel-taste), and the two kit-side mechanisms
(documentation-drift check, shortcut-debt tool), with the skills archive synced
in the same change set.

Step: toolchain skills (supports every stage; PROJECT.md roadmap — agent
capability layer). Reuse: the existing eight custom skills' adaptation pattern
(SKILL.md + ADAPTATION.md); upstream texts fetched as raw files, nothing
installed wholesale.

## Plan

1. Adapted skills (7): subagent-driven-development, planning-and-task-breakdown
   (with writing-plans blocks + to-tickets fields merged in),
   executing-plans, receiving-code-review, writing-skills, ponytail-review,
   ponytail (narrow).
2. Custom skills (3): cold-review, lesson-retrieval, channel-taste.
3. Kit mechanisms: scripts/doc_drift_check.py (from documentation-and-adrs,
   the only piece taken), scripts/shortcut_debt.py (ponytail-debt as a tool),
   rule C44 in docs/RULES.md (shortcut marker convention; the reuse ladder
   already lives in AGENTS.md).
4. Archive sync: all new skill folders copied into skills/, README inventory
   updated, per-file hash verification after a fresh fetch.
5. DECISIONS entry for the batch. No lesson appended on main (journal ends at
   L366; L375 input already queued from the P1–P6 adoption).

## Completed steps

- Upstream SKILL.md files fetched as raw text (obra ×5, addyosmani ×2,
  ponytail ×3, mattpocock to-tickets) into the build scratch dir.
- scripts/doc_drift_check.py written and run on all 18 top-level docs/*.md:
  3 current, 10 stale (code changed after the doc — a review list, not a
  content verdict), 5 can't tell (no referenced code path; never reported as
  current).
- scripts/shortcut_debt.py written; parsing proven on a planted-marker file
  (2 markers, 1 flagged no-trigger; file removed after the test). Real run:
  "No shortcut debt. Clean ledger. 0 markers, 0 with no trigger." — expected:
  the convention is adopted today, no markers exist yet.
- Rule C44 added to docs/RULES.md (marker convention + pointer to the
  AGENTS.md reuse ladder).
- Baseline doc test captured before changes: test_rules_docs fails 1 of 12
  (markdown review) on pristine origin/main, listing 23 unclassified files —
  19 of them the already-archived skills' files, plus docs/FROZEN_FORMAT_V1.md
  and others. The archive sync extends that same pre-existing list; the
  classification fix for skills/ is a separate follow-up (see DECISIONS entry).

## Results

- All ten skill folders built in ~/workspace/custom-skills/ and verified:
  frontmatter parsed (PyYAML) for every SKILL.md — valid, name matches folder,
  trigger-only descriptions; adapted skills carry SKILL.md + ADAPTATION.md;
  the three custom skills carry SKILL.md with the provenance note inside.
- Archive sync: the ten folders (17 files) copied into skills/;
  skills/README.md inventory updated to 18 skills.
- Tests: scripts/test_episode_state.py 44/44 (untouched code, sanity pair).
  test_rules_docs.py: same 1-of-12 failure as the pristine baseline; the
  sorted Unclassified list diffed before/after — growth is exactly the 17
  newly archived files, nothing else (see the DECISIONS entry for the
  recorded classification follow-up). The default acceptance suite
  (TOOLCHAIN/run.py test) is not runnable in this VM (front setup
  unprovisioned, missing Python dependencies) — no full-suite result claimed.
- Lesson: none appended on main (journal ends at L366). This build's lesson
  queued as the L376 candidate beside the L375 input in
  ~/workspace/studio-work/runtime/repo-review/lesson-queued-L376-input.json.
- Commits: kit mechanisms (scripts + rule C44) and this archive/DECISIONS
  change land as two disjoint commits on this branch; merge hash recorded in
  the batch report to the coordinator.
