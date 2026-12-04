# Build baseline — lab template-fix programme (Stage 0)

Snapshot of the pre-change state, taken 2026-12-03 on the
untouched tree before any Stage 1 edit.

- Repo: kit-builder, `origin/main` @ `6e274e9` ("W7 registered:
  D6 register-waiver path…"), branch `task/lab-fix-build`,
  worktree `kit-wt-labfix`.
- Runner: `python3.13 -B` (runtime python), `TMPDIR=
  ~/workspace/studio-work/runtime/tmp` for every suite.
- Full log: `runtime/labfix-build/baseline.log` (agent VM).

## Suite verdicts on the untouched tree

| Suite | Verdict |
|---|---|
| `scripts.test_episode_state` + `scripts.test_youtube_upload` (unittest) | PASS (RC=0) |
| `scripts/append_lesson.py verify-history` | PASS — "append-only history: PASS; append_commits=220" |
| `TOOLCHAIN/tests/test_rules_docs.py` | PASS — 12 tests, 645 s |
| Acceptance `TOOLCHAIN/run.py test` | NOT RUNNABLE in this VM's environment: the run stops at Phase 1 setup with `ValueError: Phase 1 dependency version mismatch: Pillow` — the repo lock (`TOOLCHAIN/SYSTEM/config/shared/front-requirements.lock`) pins `Pillow==11.3.0` while the VM sandbox carries Pillow 13.0.0. Environment divergence, not a code verdict; CI installs the pinned lock and is the binding acceptance proof (CI on main was green at the programme's start: 59 checks, 0 failures). An isolated-venv retry with the pinned lock is recorded separately when it completes. |

Retry record (2026-12-03, post-mortem): an isolated venv was
built with the pinned lock (pip install RC=0) and
`TOOLCHAIN/run.py test` was started in it; the process sat at
0% CPU with no output for over 10 minutes and was killed as
hung (RC=143). Local acceptance therefore remains
not-runnable on this VM for two independent environment
reasons; CI on main is the acceptance proof for every stage
of this programme.

## Pre-existing manifest facts (base tree, measured during the Stage 1 identity proofs)

Per-shot `build_manifest.mjs` runs at 1920×1080 and 960×540 on
the untouched tree:

- Golden props (26 shots): 51/52 builds OK. The one failure is
  pre-existing: `G-AnimatedLineChart-B` at 960×540 — "break note
  cannot be placed clear inside the plot" (the S14
  resolution-dependent fit class).
- E8 shotlist (66 shots): 130/132 OK; `E8_47` fails at both
  resolutions.
- E9 shotlist (54 shots): 104/108 OK; `E9_11`, `E9_40` fail at
  both resolutions.
- E10 shotlist (61 shots): 112/122 OK; `E10_08`, `E10_12`,
  `E10_15`, `E10_29`, `E10_37` fail at both resolutions.
- E11 shotlist (76 shots): 152/152 OK.

These failures are the base state. The Stage 1 identity proof
requires only that every verdict and every manifest hash is
UNCHANGED after the change — see `stage1-proof.md`.
