# 1987 Black Monday topic gate

## Goal and plan

Step: PROJECT.md Stage 4, Real Episode 1, Gate 1 topic selection and v3.1 review-packet preparation. Reuse: owner’s accepted 2008 post-Gate-5 sample and catalog rows; Gate 1 audience-selection and research-story guides; [discovery Candidate 2](topic-discovery-route.md#discovery-results--2026-11-10); [2008 topic-gate pattern](episode-2008-topic-gate.md); L200, L221, L261, L286 and L290. Read Studio catalog; no Studio changes.

Risk: an owner-selected causal question could overstate portfolio insurance as the sole trigger or cause of the entire index fall. Preserve it verbatim as the owner’s question while treating its causal premise and magnitude as research questions, not findings.

Plan: record the selection, initialize and inspect the v3.1 project, run a strictly isolated synthetic gate/planning dry pass, prepare the real packet without a real receipt, privately upload and re-download exact recovery checkpoints, and run C40 tests and same-main comparison before merge.

Authority: [standing project goal](../../DECISIONS.md#project-goal-standing), free-tier preference 2026-11-08, topic eras and pre-topic discovery 2026-11-10, scoped GitHub/gh authentication 2026-11-11, C40 standing merge and the [current owner selection](../../DECISIONS.md#2026-11-13--1987-black-monday-topic-selection-and-gate-1-preparation). This is not Gate 1 packet approval or provider execution.

## Progress

Starting Kit main `2ec21e89f91517a33e8ac8097663714ee7407157` and Studio main `bc3b1a080d2f104ad2f3bc7b1323e44c5d29ff34` matched; created and pushed this task branch before work. The first command encountered `sandbox infrastructure error`; friction search matched 48, 133, 183, 217. Existing `/data` bootstrap failed `FAIL: [Errno 2] No such file or directory: '/vercel/sandbox/data/kit-sandbox'` due to stale dependency paths; friction `No such file or directory` included 114 and 215. Preserved the existing checkout and used a fresh separate canonical bootstrap workspace `/data/episode-1987-setup`, without modifying Studio files. L200 covers this known failure. The bootstrap reported npm audit warnings, not an independently audited vulnerability count.

- `front setup --verify`: PASS, 17 locked requirements and 49 research files; five listed packages PASS, zero skipped. The user-supplied `--episode e1` failed `argument --episode: invalid int value: 'e1'` before init; exact friction search found no match. `--episode 1` then created run `RUN-20261113-first-real-episode-1987-e1` and init checkpoint SHA-256 `b7e64295886710d7083ad53475a8398de5ab80963ffcf68112700f1b762dce2c`. Preserved the failed command log outside Git.
- Fresh `front doctor --route`: project PASS, overall BLOCKED / exit 2, with research, consent, claims, script and later gates absent, as expected; no permission inferred. Init also produced untracked `TimeLedger_CHANNEL/AUDIO_POLICY.json` via the already documented channel-isolation limitation; preserved outside checkout, not committed.

## Resume here

Task in progress. Finish the real packet and private recovery checkpoints; no real topic receipt or provider execution is authorized yet. For the next owner stop and continuation, the setup `token.txt` and, only after actual Gate 1 approval, `youtube_api_key.txt` are required; never record credential values or hashes. Project path: `/data/projects/episode-1987`.
