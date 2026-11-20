# Task ledger — Recording three hard-won experiences into GitHub (2026-11-19)

Authorization: owner instructions in the main Muse on 2026-11-19 (20:09–20:10 CST): every experience must be recorded in the GitHub repos, not only in agent memory, because the agent may be lost permanently; together with the third restatement of the search-first rule. Documentation/recording work only — no E3/E4 production work, no render, no upload.

## Environment

- Kit root `~/workspace/studio-work/kit-builder`; GitHub auth via `~/workspace/studio-work/gh-env.sh` + `gh auth setup-git` before git operations; `git pull` on main first (main was `4ac5923`).
- `scripts/bootstrap_sandbox.py` FAILS in this VM (`/data` does not exist) — the known environment quirk recorded in the E4 ledger; the suite criterion is branch vs main under identical conditions.
- Branch: `task/record-experiences-20261119` from kit main `4ac5923`.
- Housekeeping note: the pre-existing untracked directory `TimeLedger_CHANNEL/` (2 small JSON files, not created by this task) blocks `append_lesson.py` (it refuses any unrelated working-tree change), so it was moved aside to `~/workspace/studio-work/runtime/` for the append step and restored immediately after; it is not part of any commit in this task.

## Gap found (verified before writing)

Greps of kit-builder and Studio on 2026-11-19 found NONE of the day's three lessons in GitHub: no picker names ("What's going on", "Sir Papion"), no `select_account`, no `client_user_mismatch`, no Personal-mode closure, no Wikimedia recipe (`TimeAndLedgerStudio` UA string). They existed only in agent memory (`MEMORY.md`) and in the local research report. `build_auth_url` still used `prompt="consent"`.

## What was recorded

### 1. Wikimedia Commons download recipe (L348 + RUNBOOK)

- Lesson **L348** (stage `research,sourcing,downloads`) via `scripts/append_lesson.py` — root cause: our own generic/library-default User-Agent = "unidentified" class (10 req/min API class; progressive CDN-edge throttle/block per Phabricator T400119), compounded by non-standard thumbnail widths and unpaced parallel fetching on a shared egress IP.
- `docs/RUNBOOK.md`, new block "Wikimedia Commons photo downloads — the working recipe" in the Studio section: exact UA `TimeAndLedgerStudio/1.0 (https://www.youtube.com/@TimeAndLedger; pedramabdollahica@gmail.com)` + library/version on every request; batched `imageinfo` (50 titles/call, `maxlag=5`, SHA-1 kept); standard widths only (20/40/60/120/250/330/500/960/1280/1920/3840; prefer 1280/1920); concurrency 1 (Robot Policy max 2, ≤25 Mbps); ≥1 s between starts; honour `Retry-After` else backoff 5→15→45→120 s; SHA-1 verify + cache; legitimate original-source splitting (LOC ≥3 s API pacing, NARA API v2 10,000/month, Smithsonian CC0 ~1,000/hour, Internet Archive); API/`Special:FilePath` do not bypass the media limit; evasion (proxy/IP/UA rotation, browser-UA spoofing) expressly prohibited; Wikimedia Enterprise is not a Commons binary route.
- Source: workspace research report `~/workspace/research_notes/wikimedia-commons-rate-limit-workarounds-20261120-0159/report.md` (+ `notes/sources.md`), official Wikimedia sources verified live 2026-11-19.

### 2. YouTube OAuth lessons (L350 + DECISIONS + RUNBOOK + tooling fix)

- Lesson **L350** (stage `studio,publication,youtube,oauth`) via `scripts/append_lesson.py`.
- `docs/DECISIONS.md`, new entry "2026-11-19 — YouTube OAuth: picker structure, Personal mode closed, weekly Testing fallback": chooser lists accounts by channel-style names; pedramabdollahica@gmail.com = "What's going on?" (pick FIRST) → brand list → "Your Money Your Life" = Time And Ledger (`UC60bHFNe0g4hlUEC1dyTdog`); wrong-entry binding happened once ("Sir Papion", `UCxLUSU0MscxJirp2z3-7a_w`; token set aside, never used); Personal mode permanently closed for brand channels (`client_user_mismatch` in every variant incl. clean incognito); Publish-app/Production dead end without an owned domain; standing fallback = External (Testing) app, one owner consent + code per ~week, token saved to disk. No token or key VALUE is recorded anywhere — existence and file locations only.
- `docs/RUNBOOK.md` upload section: corrected the stale one-time-setup text (it previously recommended "Publish app" so the token would not expire — that route is the dead end above); added the picker-order paragraph with the `channels.list` verification step and the standing-fallback paragraph with both dead ends.
- Tooling fix (the owed one): `TOOLCHAIN/SYSTEM/scripts/python/youtube_upload.py` — `build_auth_url` prompt `"consent"` → `"consent select_account"`; the no-refresh-token error message updated to match; `auth-url` output now prints the picker order. `scripts/test_youtube_upload.py` — the auth-url test now asserts `prompt=consent+select_account`. No hash pins cover this file (checked `RUNTIME_INPUT_PINS.json`, `modules.json`, `role-byte-locks.json` — no match), so no pin updates were needed.

### 3. Search-before-blocker (L349 + DECISIONS)

- Lesson **L349** (stage `process,research,blockers`) via `scripts/append_lesson.py`: research official docs/credible sources — including whether our own request shape violates the service's published rules — BEFORE reporting any blocker; a limitation may be reported only after the search is genuinely exhausted, with what was tried. Third instance in one day (Publish-app wall, OAuth channel-binding wall, Wikimedia 429 wall).
- `docs/DECISIONS.md`, new entry "2026-11-19 — GitHub-first experience recording; search before declaring a blocker" (the recording rule itself + this rule, with the gap admitted).

## Commits (branch task/record-experiences-20261119)

- `bdf388e` — Lessons L348–L350 (append-only commit: journal + generated index + pins + modules + role-byte-locks, exactly the five derived outputs). `append_lesson.py verify --commit HEAD` PASS (previous_entries=347, added=3); `verify-history` PASS (129 append commits).
- `63c8473` — DECISIONS + RUNBOOK + uploader fix + test (4 files, +43/−6).
- This ledger is committed on the same branch after `63c8473`; the branch is then merged to main and pushed (merge commit hash is in the run report; `git log` on main is the durable record).

## Tests (branch vs main control, identical conditions)

- Control on main `4ac5923` before changes: `scripts/test_youtube_upload.py` 27/27 OK; `TOOLCHAIN/tests/test_rules_docs.py` 12 tests, 1 failure.
- Branch after changes: `scripts/test_youtube_upload.py` 27/27 OK; `test_rules_docs.py` 12 tests, the SAME single failure — `test_tracked_markdown_has_no_obsolete_labels`, whose assertion lists only unclassified `test-deps/*.dist-info` text files (repo-root test-deps present in this VM; the known L347 environment artifact), identical on main. Zero NEW failures.
- `git diff --check 4ac5923..HEAD` clean.

## Not recorded / limits

- The full Wikimedia research report itself (29 sources) stays in the workspace research_notes folder; the repo carries the operational recipe + lesson + the report's location, per repo conventions (RUNBOOK holds procedures, not research archives).
- No Studio repo changes: all three experiences are kit-side (pipeline rules, upload tooling, sourcing recipe used by Studio work but owned by the kit toolchain).
