> **LEGACY — historical Studio/production workflow.** Do not use its old commands as the active Phase 1 path; see the repository README.md. Preserved for reference.

# Production focus and quiet execution (V30.2)

No new execution engine, dependency upgrades or episode maintenance. This layer wraps existing commands; it grants no approval and cannot sandbox arbitrary model tool use.

External AI provider APIs are allowed for audio only: Gemini TTS and Groq or OpenAI Whisper ASR, on the free tier only, with each run subject to the existing consent, request-cap and journal gates. Send only the minimum needed data: narration text for TTS and ASR derivative audio for ASR. All other external compute or storage is forbidden: no cloud rendering, no external hosting, and no storing project files or handoffs outside the sandbox and GitHub.

## Production versus repair

Use `python run.py workflow start PROJECT --mode production` (or existing --compact). It projects the SAME full preflight into compact status, a current task packet (goal, relevant rules, required inputs, allowed edit scope, expected output), and short blockers. STATE.json is cross-checked; a mismatch stops continuity. Existing non-compact output remains for legacy consumers, not the production model's default reading.

Default model-reading exclusions: QUALITY/, historical evidence, tests/fixtures, vendor code/node_modules, generated role duplicates, media files. Deterministic validators may read/hash what they need; these are model-context exclusions, not validation exclusions. Do not open full logs or rediscover the kit after reset. Use the fixed resume command. Relevant task rules only. During an episode, append brief lessons to the project journal; never maintain the kit.

Repair mode: `python run.py workflow start PROJECT --mode repair --error CODE --related-file PATH [--related-file PATH]`. It limits the repair packet to explicit related files; it does not waive source, lock, consent or native gates. Open only those passages and the relevant error excerpt, not entire directories/history.

## Quiet wrapper and bounded recovery

`python run.py quiet --project PROJECT [--evidence NEW_EVIDENCE] [--retry-reason REASON] -- <existing run.py command and args>` captures all child output in LEDGER_LOG_DIR (default /data/TimeLedger_LOGS) and prints one summary line with a bounded error excerpt and log path. It invokes the existing run.py without a shell; nested quiet is rejected. Use it for setup, tests, bulky JSON and production commands. Existing setup --quiet remains supported.

A failed/unknown command with identical command/project/input/toolkit fingerprints stops BEFORE dispatch. A retry reason alone is not new evidence. Changed real input bytes, code repair or newly supplied evidence can justify a new attempt, subject to every native consent/cost/recovery gate. Derived alignment/intake reports, logs/state/accounting are not treated as corrected inputs. An interrupted wrapper retains an unknown attempt, never automatically retries/cancels. This metadata is not authenticated and not an external API reconciliation tool.

## Rendering and checkpoints

`python run.py render HOST ...` uses the SAME production_guard exactly once. All render progress and final check output go to HOST/out/render-logs/. Chat receives one final line: result, decoded/encoded duration if known, output, receipt, log and bounded error. No model progress polling or automatic re-render. Use the existing process-tree/lock/transaction recovery; do not delete a lock or receipt to retry.

Opening sample <=60s and full candidate both render in the current Notion environment. Existing same-environment, consent, single-sample/single-candidate and duration checks stay mandatory. This maintenance did not render an episode.

For state-workflow projects, the existing successful owner preview-acceptance consumer immediately writes OPENING_SAMPLE_ACCEPTED and a checkpoint; the existing committed delivery consumer writes CANDIDATE_COMMITTED and a checkpoint AFTER all original whole-candidate and duration checks. Explicit state mark of acceptance also requires owner message and actual --evidence, but the state itself is never media approval. Old projects without STATE.json are not migrated. Failures after an acceptance receipt preserve it; repair checkpoint storage, do not re-render/re-accept to erase it. CHECKPOINT_STATUS.json gives the local zip; persist finished work in GitHub in accordance with the current storage rule. Preserve historical evidence.

## Lightweight code-owned telemetry (P3)

Commands/state transitions append runlog.jsonl in the actual project (never manually authored by the model). Rows include stage, attempt, retry reason, accepted/rejected/unknown, external_cost_usd and token usage. Outcome is command/state observation, NOT media/owner/publication approval. Canonical run.py wraps its unchanged dispatcher; state commands also log for direct/role consumers. The same invocation ID avoids duplicate rows. Read-only status/preflight/help and source maintenance commands stay read-only/clean. No host usage is inferred: absent reports are literally "unknown". Optional host inputs are LEDGER_EXTERNAL_COST_USD, LEDGER_TOKEN_USAGE_JSON (input_tokens/output_tokens/total_tokens) or LEDGER_TOKENS_USED; supply per-step values, not repeatedly reused session totals. LEDGER_RETRY_REASON records the reason; it does not override recovery guards.

JSONL append uses a local file lock; corrupt telemetry refuses rather than silently replacing history. Caught interruption is unknown, never acceptance or an automatic retry. Abrupt host termination can still lose the final in-flight row. Checkpoints include the run log; automatic accepted-stage checkpoints include the already-recorded acceptance-state step. A checkpoint does not include the later observation of its own completed creation, avoiding circular state. Direct legacy library calls without the new state/quiet/front-door hooks are not retroactively reconstructed. No tokens or historical account costs were read or invented.
