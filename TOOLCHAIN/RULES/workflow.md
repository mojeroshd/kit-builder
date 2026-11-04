> **LEGACY — historical Studio/production workflow.** Do not use its old commands as the active Phase 1 path; see the repository README.md. Preserved for reference.

Before the FIRST topic suggestion, read `BOUNDED_EXECUTION.md` and the existing approved caps; do not silently expand the bounded research decision.

Use `EVIDENCE_TOOLS.md` for research reuse and `POLICIES.md` → Decision economy and research stop.

# Workflow — generated from workflow.json

Use POLICIES.md, `PROJECT_MEMORY/CURRENT_STATE.md`, and the project journal. This is the quick route; stage contracts, blockers, and decisions are defined once in workflow.json and surfaced by the preflight.
When relevant, use `TASK_BRIEFS/`, `SCOPED_REVIEW.md`, `SINGLE_CHAT_OPERATOR.md`, `AI1_AUTONOMY.md`, `RESEARCH_STORY.md`, `AUDIENCE_SELECTION.md`, `OFFLINE_AUTHORING.md`, and `CHANNEL_CONCEPT_EN.txt`. These are stage references, not extra approval checkpoints. Before AI1 research/resume or accepting its handoff, read `AI1_AUTONOMY.md`; role labels and local PASS are not acceptance.

## Start once per unchanged project context
python run.py workflow start PROJECT --compact; use --require-execution-context when the next action depends on execution prerequisites is read-only. Standalone exports use `python kit.py start PROJECT --compact`. Add --require-execution-context when execution is actually next; `python kit.py start PROJECT --require-execution-context` remains available. Repeat after project inputs, runtime, or execution context change. It grants no authority. Stop before optional installation/download/providers. Independent read-only and explicitly offline work may continue without claiming production readiness.
If a runtime is needed, read WORKING_RECIPE.md and run `python run.py setup --project PROJECT` without `--fetch`; setup validates the exact recipe before writing. Fetch only with current permission. Native action gates still recheck scope and hashes immediately before dispatch.

## Stage route
### inputs — Complete source-grounded YouTube episode research, with an enforced owner-transcript stop, before dependent production.
Next: python run.py research status PROJECT; then research select/import-transcript/bind-comparison under RULES/research-story.md; these commands never call an API or fetch captions
Done when: Local draft/index integrity is NOT stage completion. Subtitle/comparison readiness requires actual selected owner files and comparison, then unchanged independent research/text reviews and formal binding.
Resume: Project-local EXPERIENCE_JOURNAL.jsonl plus unchanged actual inputs; run.py workflow start PROJECT

### audio — Lock narration, whole-episode treatment and bounded execution scope, then prepare audio and one opening sample.
Next: After existing Text Lock: python run.py audio owner-export PROJECT --host HOST --script HOST/01_SCRIPT.md; WAIT for owner audio, then owner-intake, owner-align, owner-confirm. OWNER_AUDIO.md governs; legacy synthesis below requires explicit opt-in.
Done when: Actual bound audio artifacts, journal and applicable review records
Resume: Preserve request attempts, unknown usage and existing receipts; never reset for new chat

### candidate — Produce one gated native full candidate after source feasibility and opening review.
Next: python run.py audio audit-clock --host HOST --timing TIMING (read-only metadata audit; NOT media execution or approval)
Done when: One actual full candidate with execution evidence and exact media hash
Resume: Keep candidate bytes, exact hashes and terminal result; resume acceptance without re-encoding

### delivery — Accept the same candidate bytes and package real publishing assets without redundant content review.
Next: Existing project_workflow.py delivery ROOT --media FILE --gate FILE (valid actual reviews required)
Done when: Same accepted candidate identity and verified real asset package
Resume: Use exact accepted file hash and existing scoped reviews; no encode simply for packaging

### close — Archive real records and feed tested reusable lessons back into this kit.
Next: Read RULES/maintenance-memory.md; append project observations and propose evidence-backed reusable lessons; promote only in authorized source consolidation, then build/check/test/package extracted bytes.
Done when: One clean starter and separate retention record if needed
Resume: Clean starter has no selected topic, episode approvals, usage reset or current account session

