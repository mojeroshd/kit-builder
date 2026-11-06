# Sandbox bootstrap

## Goal and discovery

Provide one idempotent, fail-fast setup command for a fresh canonical sandbox, both full repositories, safe reusable setup token, honest local Git identity, externally installed dependencies and per-command authenticated Git. Do not change EP2 or infer render/publication approval. Started from main `84a734962805e257fa9a23c8fcbbd38b0831e282` in `/data/kit-bootstrap`; created and pushed `task/sandbox-bootstrap` only after the EP2 offline rebuild `PASS`, SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`. Studio main inspected read-only at `748917590f57977a356424f4ef6d47d006257169`, `/data/studio-bootstrap-read`.

Read Kit Builder `AGENTS.md`, all active rules and all 199 journal entries, both READMEs, the complete `docs/FRICTION_LOG.md` and `docs/ledger/task/rehearsal-02.md`, plus Studio `docs/ledger/task/rehearsal-02-render.md`. Discovery before implementation:

| Setup item | Evidence / lesson | Planned response |
| --- | --- | --- |
| Persistent one-token private location, correct mode, missing-token error | C13–C14, L113; Studio render ledger | Reuse verified existing 0600 outside-repo file or safely import the owner-supplied attachment; never log or delete it. |
| Missing local Git identity | L153, Rehearsal 02 friction 4/80; Studio render ledger | Set the existing observed `Notion AI` agent identity locally in each new clone, not globally. The prompt's L199 identity reference is inaccurate: L199 is compositor evidence; the identity problem is L153 and the Studio ledger. |
| Full clones and all remote branches, real Git metadata | L61, L160; friction 42/96 | Full clones with wildcard remote fetch refspec; verify non-shallow state and actual origins. |
| Canonical working paths and remounted workspace, masked failed command | C09, L130, L159; friction 41/48/87/96; Studio ledger | Resolve the current sandbox's workspace, explicitly select checkout working directories and fail on errors; never assume the previous mount. |
| Command-scoped Git credentials, secret-safe handling | L193, C13–C14; friction 3/51 | Provide a command-scoped authenticated Git route, with no token in Git config or URLs; fail clearly on access failure. |
| Pinned Python dependencies outside checkout, test worktree resolution | L155/L187, friction 21/57/58 | Install externally and expose the pinned recipe to each clone/worktree without copying installed Markdown into the checkout; retain dependency and documentation checks. |
| Studio Node, locked npm graph, Python/Pillow/OpenCV/NumPy, ffmpeg and pinned browser | L09/L22/L29/L58, Studio README/render ledger | Prepare the actual locked graph outside checkout, expose it to existing Studio paths and verify prerequisites without rendering. Preserve npm vulnerability warnings; do not silently upgrade. |
| Guessed paths/working directory and relative research DB | L152/L197; friction 2/18/61/72/77/87 | Report exact checkout paths and provide explicit repository-scoped commands; research database choice and quota history remain project-specific and cannot be decided by bootstrap. |
| Missing configured release inputs in Studio full tests | L192; Studio render ledger | Bootstrap is environment setup, not handoff intake: report that each configured release must be separately verified/staged before full Studio tests; do not fabricate releases or skip gates. |
| Provider keys, fresh consent and compositor evidence | friction 59/99 and Studio render ledger L199 | These are project/approval prerequisites, not sandbox dependencies; do not fetch provider keys, reuse restored consent, or manufacture evidence in bootstrap. |

Next: red tests, minimal implementation, green fresh/rerun/missing-token tests, docs and active acceptance, legacy comparison, append-only lesson and merge.

## Implementation and verified setup

- Initial unit red: `Ran 3 tests ... FAILED (errors=3)` before `scripts/bootstrap_sandbox.py` existed. Green after implementation: `Ran 3 tests ... OK`. Added tests for scoped host/protocol credentials and repair of a single-branch fetch configuration.
- Real install exposed npm `double-loading config "/dev/null" as "global", previously loaded as "user"`; separate empty configuration paths fix it. A real checkout also showed `?? test-deps` and `?? node_modules`: trailing-slash ignore patterns do not ignore symlinks. Red: `Ran 5 tests ... FAILED (failures=1)`; local `.git/info/exclude` entries preserve repository content and correct this. Green: `Ran 5 tests ... OK`.
- Final real fresh run: `python3 -B scripts/bootstrap_sandbox.py --workspace /data/bootstrap-live-3 --token-file <owner token path>`: `fresh: PASS (real Git clones, Python install, npm ci, Remotion browser)`; both checkout statuses clean. npm reported audit warnings; dependency versions were not silently changed.
- Actual second run, omitting `--token-file`: `rerun: PASS (30498 entries, 0 changes)` comparing path, mode, size, mtime and link target. No remote changes occurred between runs. Missing-token test in `/data/bootstrap-missing`: `FAIL: Setup token missing; provide --token-file with the owner-supplied file`; no workspace was created there. Secret content is deliberately omitted.
- Unmodified default paths: `python3 -B scripts/bootstrap_sandbox.py` (add `--token-file PATH` if missing). The command prints the `activate.sh` to source in each shell and scoped Git helper. Non-default paths use `--workspace`. The helper only supplies credentials for HTTPS github.com, never persists them in Git config, and only accepts fetch/pull/push/ls-remote.
- Project-specific quota DB selection, provider credentials, release-input staging, and compositor evidence remain independent prerequisites; bootstrap does not claim to satisfy them. Prompt cited L199 for Git identity; L199 actually concerns Studio evidence, while L153 and the Studio ledger establish the identity issue.
- Offline EP2 check before this step's push: `PASS sha256=05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`.
- Custom workspace correction: the first helper message omitted `--workspace`, so it would have selected the default workspace. Regression red `Ran 6 tests ... FAILED (failures=1)`; green `Ran 6 tests ... OK`. Actual custom-workspace scoped `ls-remote` succeeds with the corrected argument; the activation and helper paths are shell-quoted.
- Bootstrap implementation commit `bf2cbb2e8aa40f29ceaa18727bd4d89ddafcd06e`; append-only lesson commit `6cf30dac9d7da4f74536528053f6b0cfaec662b0`: `L200`, verified 199 previous entries unchanged.
- README prerequisite inventory also included OpenSSL: now checked before cloning along with Git, Python, Node, npm and ffmpeg/ffprobe. Red for missing OpenSSL: `Ran 7 tests ... FAILED (errors=1)` (without the check the test continued to a missing fixture Remotion executable); green: `Ran 7 tests ... OK`. No provider request occurred.
- Workspace correction commit `e1f355e`; append-only invocation lesson `L201` in `353381417b2b602579ec94da213e31bf35dbc387`.
