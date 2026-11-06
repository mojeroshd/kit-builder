# Documentation single source — task ledger

- Goal: classify and reconcile root and docs Markdown with the single rules source; refresh advisor status and enforce coverage.
- Plan: discovery; red checks; reconcile docs and C38; green checks; append lessons; acceptance and same-main legacy comparison; merge.
- Initial main `881ab5baa24d67d099ef507244de6ffce29fbc14` differs from requested `3ae677c`; the additional merge records L178–L179. Branch pushed before edits. Canonical checkout `/data/kit-docs-single-source`.
- Existing doc test uses `git ls-files -- *.md` across tracked Markdown but only checks two obsolete labels; it has no content contradiction check or classification. It did inspect PROJECT.md for those labels, contrary to the proposed fixed-file-list diagnosis.
- Consumer verification says not to put the GitHub token in a file (C13 conflict); K13/K14 and this task protect that section. Plan: mark only that instruction superseded above the section; do not change its bytes.

## Discovery inventory

| File | Role | Contradiction (rule) | Planned action |
| --- | --- | --- | --- |
| `AGENTS.md` | entry point | none | keep |
| `APPROVALS.md` | decision history | none | keep |
| `CURRENT_STATE.md` | dated project state | stale active status and AGENTS rule; C24/C33 | superseded |
| `HANDOFF_SPEC.md` | consumer contract | token-file prohibition conflicts C13; consumer section protected K13/K14 | superseded (token-storage wording only; section unchanged) |
| `KB_PLAYBOOK.md` | old operating rules | competing rules and outdated start order; C26/C33 | pointer |
| `LESSONS.md` | generated journal index | none | keep |
| `PROJECT.md` | old project overview | token file, fixed path, obsolete rules/status; C09/C13/C33 | pointer |
| `README.md` | setup and operations | v2 presented as current, asks owner for transcripts; K13/C15 | targeted correction |
| `START.md` | entry pointer | none | keep |
| `START_HERE.md` | entry pointer | none | keep |
| `START_HERE_FA.md` | Persian entry pointer | none | keep |
| `STATUS.md` | old status | stale counts and no dated snapshot; C24/A09 | pointer |
| `docs/ADVISOR_HANDOFF.md` | advisor status | stale status; A09/C24 | update |
| `docs/ADVISOR_QUEUE.md` | historical prompt queue | stale section reference; A09/C33 | targeted correction |
| `docs/ADVISOR_SKILL.md` | advisor pointer | none | keep |
| `docs/ADVISOR_START.md` | advisor entry point | none | keep |
| `docs/BASELINES.md` | baseline history and current pins | v3 transition wrongly current; C24/K11 | historical label |
| `docs/CHANNEL.md` | creative direction | asked owner to find transcripts, C15 | scoped supersession and correction |
| `docs/CLEANUP.md` | historical cleanup evidence | none | keep |
| `docs/FRICTION_LOG.md` | historical friction log | none | keep |
| `docs/GROQ_WHISPER_LIVE_CHECK.md` | historical live-check evidence | none | keep |
| `docs/LEGACY_STUDIO_TESTS.md` | historical legacy inventory | old count as current; C24/K15 | superseded |
| `docs/PHASE1_ISOLATION_REPORT.md` | historical investigation | old acceptance policy as current; C24/K15 | superseded |
| `docs/RULES.md` | canonical active rules | C38 owner decision missing | add C38 |
| `docs/STUDIO_TEST_DEPENDENCIES.md` | historical investigation | old acceptance policy as current; C24/K15 | superseded |
| `docs/agent-skills/kit-builder-agent-SKILL.md` | Kit Builder skill | duplicated outdated working rules and lesson destination; C33/C34 | pointer |
| `docs/agent-skills/studio-agent-SKILL.md` | Studio skill | duplicated outdated working rules and lesson destination; C33/C34/C36 | pointer |
| `docs/ledger/handoff-v3-contract.md` | task ledger, historical evidence | none; historical observations preserved | keep |
| `docs/ledger/rehearsal-01-handoff-v3.md` | task ledger, historical evidence | none; historical observations preserved | keep |
| `docs/ledger/rehearsal-teapot-dome-resume.md` | task ledger, historical evidence | none; historical observations preserved | keep |
| `docs/ledger/task/advisor-lessons-1.md` | task ledger, historical evidence | none; historical observations preserved | keep |
| `docs/ledger/task/agent-lesson-capture.md` | task ledger, historical evidence | none; historical observations preserved | keep |
| `docs/ledger/task/docs-single-source.md` | task ledger, historical evidence | none; historical observations preserved | keep |
| `docs/ledger/task/rules-doc-legibility.md` | task ledger, historical evidence | none; historical observations preserved | keep |
| `docs/ledger/task/rules-doc-shot-bounds.md` | task ledger, historical evidence | none; historical observations preserved | keep |
| `docs/ledger/task/rules-studio-doc.md` | task ledger, historical evidence | none; historical observations preserved | keep |
| `docs/ledger/task/single-rule-source.md` | task ledger, historical evidence | none; historical observations preserved | keep |

## Documentation test and reconciliation

- Red before documentation repair: `FAIL: test_tracked_markdown_has_no_obsolete_labels (__main__.RulesDocumentation.test_tracked_markdown_has_no_obsolete_labels)`; `Ran 5 tests in 1.351s`; `FAILED (failures=1)`. Diagnostic output included `Obsolete active guidance: PROJECT.md` and the missing classified/pointer notices. Fixture checks also reject zero inspected files and a new unclassified file.
- Green after repair: `Ran 5 tests in 1.486s` / `OK`. The test classifies every exact root/docs Markdown path with a reason, inspects the filesystem rather than only tracked paths and scans active guidance for observed obsolete patterns. Historical records, generated index and protected contract have distinct checks.
- The Consumer verification body is byte-identical: 5,864 bytes; SHA-256 `b4ca378210a586906acf8cd382dcd4a98c3c6e7dca2ce9cb2c41809bb7fba07d` before and after. Only an external scoped supersession notice was added. No frozen EP2 contract/release was changed.

## Status evidence and additional friction

- Refreshed handoff from the supplied sections and GitHub at the time noted there; Studio main `68bfa56` merged doc2, whose release exists. Kit Builder main `881ab5b` is a descendant of expected `3ae677c` and adds L178–L179. Source status was older, not a reason to reset newer commits.
- First discovery commit failed because the fresh clone had no Git author identity (`Author identity unknown`); set repository-local agent identity matching prior commits and retried successfully, without changing global configuration.
- C38 is about correcting documentation contradictions; it does not waive the separate scope-explicit provider, production, render or other action consent required by C16–C17, C29 and K06.
- Baseline legacy command on `881ab5b`: `{"scope": "Full legacy suite", "ran": 1258, "failures": 2, "errors": 89, "skipped": 0, "successful": false, "suites": 42, "suites_passed": 22, "handoff": null, "report": "/data/kb-docs-legacy-base"}`.


## Additional full-content discovery

- The initial inventory incorrectly marked `docs/CHANNEL.md` as clean. A full read exposed its instruction to ask the owner for transcript sources, contrary to C15. Preserved creative direction, corrected that operational sentence and added a scoped notice. `docs/BASELINES.md` also labels its historical baseline-change standard as superseded by the active rules. README no longer tells agents to stop safe discovery at every failed check.
- Added the observed CHANNEL wording to the test. Red on unchanged source: `FAIL: test_tracked_markdown_has_no_obsolete_labels (__main__.RulesDocumentation.test_tracked_markdown_has_no_obsolete_labels)` / `Obsolete active guidance: docs/CHANNEL.md` / `Ran 5 tests in 1.310s` / `FAILED (failures=1)`.
