# Advisor status

Status and ordered open items only. Active rules: `docs/RULES.md`. Lessons: `TOOLCHAIN/RULES/experience-journal.jsonl`. GitHub observations are snapshots, not approvals.

## System

- Kit Builder produces research, a sourced claim ledger, locked narration, audio and timing, and a verified versioned handoff; Studio verifies the release through its Consumer verification procedure, sources assets and produces guarded test renders. The repositories remain separate; the release is their interface.
- Rules and the lesson journal are owned in Kit Builder. Studio may contribute lessons only through the script and branch process in C36–C37. Setup uses the one persistent credential described in C13–C14.

## Current state

- **GitHub as of 2026-11-06 13:09 UTC:** Kit Builder `main` is `881ab5baa24d67d099ef507244de6ffce29fbc14`, not the handoff's `3ae677c`; the latter is an ancestor. The additional merge records Studio lessons L178–L179. The present documentation task began from that head; its later merge is not represented as a verified current head here.
- **GitHub as of 2026-11-06 13:09 UTC:** Studio `main` is `68bfa560f489d85d348418f506cbec4a940906ed`, merging `task/doc-shot-v2`; that remote task branch no longer exists. Studio `task/rules-pointer` remains at `50a4135d844d6ed25c69fe90311677a8abc6b4c1`. Its ledger records a paused inventory of 21 areas, with seven partial mappings and a README token conflict; S36–S43 address the corresponding areas but the branch has not yet completed its own checks or merge.
- **GitHub commits as of 2026-11-06 13:09 UTC:** Kit Builder `27d82df`, `b60f4d2`, `115221d`, `959b289`, `8c9329a`, `dbc95c8`, `a03a5b2`, `793ef30`, `3ae677c` and baseline pin `904c31d` exist. They record, respectively, v3 scoped export, rehearsal handoff, advisor lessons, rules consolidation, Studio rules, lesson capture, composition bounds, a Studio lesson and document legibility rules. Studio `e6f483d` and `35c6333` are historical commits; `d21e3ac` is the doc2 render commit. These are historical observations, not current branch heads.
- **GitHub release as of 2026-11-06 13:09 UTC:** Kit Builder [`rehearsal-01-handoff-v3`](https://github.com/mojeroshd/kit-builder/releases/tag/rehearsal-01-handoff-v3) is a private-repository pre-release; `HANDOFF_V3.zip` is 2,508,874 bytes and SHA-256 `897f50fe08899d09753f5e000871f6f42c89b9c1f7398938a4f6e4668ac74c43`. Baseline `904c31d` records 7 members, 9 shots, 0 gaps and EXPORTED. Frozen [`ep2-handoff-v2`](https://github.com/mojeroshd/kit-builder/releases/tag/ep2-handoff-v2) remains present; its ZIP is 19,633,404 bytes, SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`.
- **GitHub release as of 2026-11-06 13:09 UTC:** The private project checkpoint pre-release `project-RUN-20261105-teapot-dome-leases-e3` contains the reported checkpoint SHA-256 `c9555ae215f4b21b54375494686b488bdcfa8cd493e79fcfc4e63fbcfb4b4275`.
- **GitHub releases as of 2026-11-06 13:09 UTC:** Studio private-repository pre-releases `test-rehearsal-01`, `test-rehearsal-01-doc1`, `diag-rehearsal-01-doc-sharpness`, and [`test-rehearsal-01-doc2`](https://github.com/mojeroshd/studio/releases/tag/test-rehearsal-01-doc2) exist. The diagnostic release contains three labelled still assets; the owner previously selected the full clause at approximately 34.6 px, according to the supplied handoff. Diagnostic images are not acceptance evidence.
- **GitHub release as of 2026-11-06 13:09 UTC:** `doc2` contains a 960×540, 1,562-frame video rendered at Studio commit `d21e3accbb6bb27c029897319b355f39506e6dcb`, SHA-256 `27ec74d93f73ca14bac8e326cc5fa090fe089cf2269846840648282731d0b86a`, plus contact sheet and notes. Its release notes report evidence and full-frame PASS, 165 tests OK, 1.5 s establish, 1.2× end scale, peak speed 0.2298126722×/s, 32.05 px highlight, 4.5 s hold and two authored text groups. These are release-reported measurements, not a new independent rendering or human approval.
- Doc2 still has eight text-only shots. Its notes do not claim human listening or target-device readability approval; the measured highlight clears the minimum by only 0.05 px. The handoff reports the owner's prior rejection of doc1's zoom. A full EP2 encoded-video byte comparison was not performed; 48 sampled frames were reported byte-identical.

## Timeline and next work

A thin rehearsal proceeded through the frozen v2, minimal v3 contract, scoped export, version-aware Studio intake, text-only test, first archival document and doc2 after the owner's diagnostic decisions. The journal currently includes Studio's doc2 lessons L178–L179.

1. The owner has not yet been recorded as reviewing doc2. Review B1_C1 against the release's second-by-second description and listen to the actual video; this is distinct from the automatic gates.
2. Complete Studio `task/rules-pointer` only after reconciling its inventory with current rules and its README with C13, then run its requested checks.
3. The outgoing handoff proposed one scene-catalog improvement per round, then real assets for the other eight shots. This is future work, not completed or approved visual design.
4. The outgoing handoff proposed improving journal indexing, periodic retrospectives and agent skills. Those ideas are not implemented or new active rules.
5. Before public video publication, review the [Remotion licence](https://www.remotion.dev/docs/license/pricing); free-tier eligibility is unverified.

## Known friction backlog

Reported historical friction, not independently retested in this documentation task: the exporter displays `--ledger` as optional when the rehearsal needs it; a failed front doctor can write `TimeLedger_CHANNEL/AUDIO_POLICY.json`; Studio `npm ci` reported 12 high vulnerabilities; the handoff title still mentions v2; caption continuous reading time is not covered by the label gate; source inventory previously reported 678 missing files; a legacy journal-application gate rejects migrated lessons; some LOC photos failed the location-label rule; money-flow is not yet supported. Do not interpret these observations as permission to alter gates or run an audit fix.

**GitHub/test snapshot as of 2026-11-06 13:09 UTC:** the Kit Builder baseline legacy run on `881ab5b` reported 1,258 tests, 2 failures and 89 errors; acceptance plus no new legacy failure IDs remains the merge criterion.

## Research references for later evaluation

The outgoing advisor listed these ideas as candidates, not installed dependencies or verified decisions: obra/superpowers (evidence tables, ledgers and test-first skills), mattpocock/skills (reference handoffs and retrospectives), anthropics/skills (skill structure), addyosmani/agent-skills (threshold rationale and ratchets), ponytail (reuse ladder), claude-mem (typed compact lesson index), remotion-dev/skills (timing, highlights and maps), cathrynlavery/diagram-design (Sankey and layout), Barty-Bart/motion-graphics (plan tables and contact sheets), and emilkowalski/skills (easing and review). The handoff recommended avoiding GSAP as a dependency, Composio, hooks, auto-updating installs and Graphite as a runtime; licence claims and suitability have not been independently checked here. Archival-image licensing remains a separate project responsibility.
