> **LEGACY — historical Studio/production workflow.** Do not use its old commands as the active Phase 1 path; see the repository README.md. Preserved for reference.

# Working software recipe — use the proven choices, do not rediscover them

Fixed user context: Notion AI. Reinstallation is acceptable when files are absent; version exploration is NOT the normal workflow. Do not ask the user again for already-recorded tool/version facts.

Before dependent production work, run `python run.py workflow start PROJECT --require-execution-context` once for the current project state. On BLOCKED_EXECUTION_CONTEXT stop production-dependent setup; read-only recipe diagnosis or explicitly offline preparation may continue without claiming authority. A metadata pass is not approval. Do not add a separate routine `recipe check`: startup validates the pinned recipe, and `setup --project` revalidates it at the write boundary. Run `python run.py recipe check --project PROJECT` (standalone: `python working_recipe.py check --project PROJECT`) only to diagnose a reported recipe mismatch. Use setup/reuse only when a runtime is needed; `--fetch` requires current installation permission. Rerun the read-only startup only after project inputs, runtime, or execution context changes. Native action gates still validate current action scope and hashes immediately before dispatch.

Use `python run.py setup --project PROJECT` to discover/verify/reuse. If nothing is accessible, request actual current installation permission once, then use the SAME command with `--fetch`. This is reinstalling a known combination, not finding versions. Existing setup downloads pinned artifacts, uses frozen lock and no lifecycle scripts/retries, and includes its real one-second AV health test. Reuse and `--verify` check actual byte inventories; they do not replay a smoke video or inherit project permissions.

Successful historical choices: Node24.22.1, pnpm10.34.7, Remotion4.0.534, React/ReactDOM18.3.1, TypeScript5.6.3, Chrome for Testing153.0.8010.12; complete transitive dependency versions/integrities are in the unchanged pnpm lock. Exact Python3.13.15, ffmpeg/ffprobe7.0.2 and OS/isolation prerequisites remain in exact-environment.json. Do not substitute globally installed versions. modern-2026-10 remains only for explicit old-host verification, not a fallback. Optional ASR/provider/model routes are not certified by this recipe; known missing capability is a bounded unresolved branch, not a reason to explore random software.

Render through existing production_guard and pinned dispatch, never a direct unguarded workaround. Permission, source/transcript, timing, factual and AV gates are untouched. This recipe does not solve the separate authority block identified in v18 and must never be sold as a complete end-to-end tested kit. Installation/tool-choice checks do not need API keys or selection of an old narration session. Do not silently rerun a failed/partial install, overwrite evidence or reset UNKNOWN; report the exact stage/input and propose a separately reviewed repair.

Historical observations establish what worked then. New maintenance tests only establish current recipe wiring/drift detection, not a newly successful installation or episode render. Documentation, code and exported role inputs must agree.

## Relocated or lost runtime: diagnose before installation

A historical runtime-reuse.json binds a particular host location, source workspace and installed-byte inventory. A restored source ZIP does not restore those files. The compact preflight now exposes a host-location mismatch before expensive stages; metadata presence is not runtime readiness.

1. Preserve the binding, setup/failed-attempt markers and historical reports. Never edit the host pointer, delete a marker or replace the source inventory to force a successful check.
2. Verify actual archive contents and the original project location first. Recover exact retained project/dependency files when available; do not infer missing raw aligner results from a timing summary.
3. Use canonical `python run.py setup --project PROJECT` for discover/verify/reuse. Use the existing explicit workspace route only for a separately authorized exact environment recovery, not to reset a failed setup or manufacture an attachment.
4. If the exact runtime is genuinely absent and installation is currently authorized, the existing pinned setup/fetch route remains available. It performs its own OS-isolated AV smoke. No upgrade, alternate package graph, raw-browser fallback or episode-render grant follows from setup success.
5. A newly installed exact-version environment can have a different installed-byte inventory. Its new observation does not authenticate the old binding. Attach/rebind only through a supported explicit route; if the required route/evidence is unavailable, preserve that blocker.

The observed exact environment can work when permission and OS capabilities exist; do not indefinitely describe rendering as impossible solely from absent cached binaries. Conversely, do not promise future recovery from version strings alone.
