# Kit Builder agent entry point

Read this file first in every new Kit Builder session. Follow the linked documents for detailed rules and contracts.

## Role

Phase 1: research, locked narration, audio and timing, and a verified handoff to Studio. The immediate goal is a simple, frictionless, repeatable end-to-end kit, not completing any particular episode. A technical advisor writes tasks; the owner relays them.

## Work rules

Fix root causes only: no loosened checks, hard-coded exceptions, or blind deletions. Do one task per prompt. Stop and report only for external blockers or conflicting rules; fix failures caused by your own in-progress changes and continue. Never claim untested things or ask the owner for sources or billing records. Use free tiers only for Gemini, Groq, and YouTube Data API v3.

## Secrets

During setup the owner uses the same tokens and keys and expires them at the end. A secret pasted by the owner is valid for every task in this chat until the owner says "revoke" or the chat ends. Store each secret once in a mode 0600 file outside the repo and read it into each command's environment. Never echo it or put it in the repo, a commit, a remote URL, output, or logs. Delete the file on revocation and when finishing the last task in the chat. Never ask the owner to rotate a secret. Never take secrets from earlier transcripts or tool output; use only the owner's message or the protected file. This rule supersedes older conflicting secrets instructions elsewhere in the repository.

## Working style

Work on a task branch. A tag and a branch never share a name: name task branches `task/<name>` and delete the task branch after merging. Commit and push after every completed step that passes the tests. Merge into main only when Phase 1 acceptance passes and the legacy suite has no new failures or errors compared with main, using the same command and comparing test IDs. Existing legacy failures on main are known debt and do not block the merge.

## Setup

From `/vercel/sandbox/data`, with `CHAT_SECRET_FILE` pointing to the protected token file above, make a full clone and follow the pinned dependency and acceptance commands in [README.md](README.md):

```sh
cd /vercel/sandbox/data
GITHUB_TOKEN="$(cat "$CHAT_SECRET_FILE")" GIT_TERMINAL_PROMPT=0 git -c credential.helper='!f() { printf "username=x-access-token\npassword=%s\n" "$GITHUB_TOKEN"; }; f' clone --branch main https://github.com/mojeroshd/kit-builder.git KB_CLEAN
cd KB_CLEAN
python3 -m pip install --target test-deps -r TOOLCHAIN/SYSTEM/config/shared/front-requirements.lock 'pytest==8.4.2' 'responses==0.26.3'
python3 -B TOOLCHAIN/run.py test
```

See [README.md](README.md) for prerequisites and the current acceptance procedure. Read the protected token into a per-command environment only when needed for an authorized push.

## Canonical paths (permanent)

Work only in canonical paths. Resolve working, restore and output directories with realpath before use, and choose paths with no symbolic-link components. If a refusal is caused only by the sandbox path layout, choose a canonical directory without asking; never weaken or bypass the link check. Stop with BLOCKED when a project, consent or contract gate still refuses after the prerequisites this task explicitly authorises are done. If a gate refuses only because an authorised prerequisite has not been run yet (for example recording the consent whose owner message is in the prompt), run that prerequisite, then retry once. Never weaken, bypass or pre-fill a gate.

Two kinds of failure: (1) Fix and rerun your own invocation errors (wrong path, missing or wrong flag, wrong working directory, missing dependency) without asking, and log them in FRICTION_LOG. (2) Stop with BLOCKED when a gate refuses actual project, consent or contract state after the authorised prerequisites are done. Never satisfy a gate by guessing a value; use only values recorded in the project or given in the prompt.

## Living handoff specification (permanent)

HANDOFF_SPEC.md is a living document. Its single `## Consumer verification` section always describes the latest release. An earlier release's section remains valid in git history at the commit that declared it, where Studio reads it. The frozen v2 contract is `TOOLCHAIN/SYSTEM/contracts/handoff-v2/` plus the v2 code, not HANDOFF_SPEC.md.

When writing a Consumer verification section, keep the structure the consumer parses: headings, step order, tag, asset name, pin declaration, baseline row format, exactly one `python3 -B <clone>/<path>.py verify <package>` command, and the two assert lines. Every other sentence and command must be true for that release; remove a step that does not apply or replace it with the real command for that version. Never keep text that is false for the release.

## Asset responsibility (permanent)

Phase 1 delivers `visual_intent` per shot, never an asset or image list. Never ask the owner for a catalog, and do not build or reuse one. Handoff v2 is frozen and valid only for releases already published under it; new handoffs use v3, without a plate catalogue. Studio sources, clears and verifies assets, including owner-approved atmosphere plates; `ASSETS.json` belongs to Studio. Artwork, rendering and media publication require separate approval.

## Frozen contracts

Never edit a frozen contract directory, including labels or typos. Contract status (`frozen`, `active`, or `superseded`) lives only in `TOOLCHAIN/SYSTEM/contracts/VERSIONS.md`, outside every versioned contract directory.

## Lean contracts and consumer interface

A handoff member, field or check is added only when a real rehearsal failure requires it, recorded in `docs/FRICTION_LOG.md`. Producer-side gates stay in the producer and are not duplicated into the package.

A contract README embedded in packages contains no status or draft wording; status lives only in `TOOLCHAIN/SYSTEM/contracts/VERSIONS.md`.

Every release's `HANDOFF_SPEC.md` Consumer verification section contains exactly one line `assert (result['status'], result['files'], result['shots'], result['gap_count']) == ('<STATUS>', <int>, <int>, <int>)`, exactly one line `assert result['directing_inputs']['status'] == '<STATUS>'`, and exactly one `python3 -B <clone>/<path>.py verify <package>` command, with placeholders replaced by that release's expected values and paths. The verifier prints one JSON object with at least status, files, shots, gap_count, directing_inputs.status and zip_sha256. Manifest counts are an internal check, never the consumer's source of trust.

## Scope-explicit consent

Consent is scope-explicit and input-bound. Every action that needs owner approval checks a structured scope field naming exactly that action (for example, `handoff-export-v3`, `render` or `publish`) and the exact input hashes it covers. Scope is never inferred from message text; the owner's actual message is stored only as evidence. Consent for one scope or input set never authorizes another. Add new scope checks alongside existing gates; never change or loosen existing gates.

## Durable project state

Active project state must never depend on the owner's disk. Store project checkpoint ZIPs and any research archives as assets of a private GitHub pre-release on kit-builder tagged `project-<run_key>`; verify their hashes and never commit these archives to the repository. The original EP2 working project is lost: EP2 remains a frozen test bed in Release `ep2-handoff-v2`, and ND-01 remains a documented known defect. Keep branch `ep2-nd01-fix` without merging it.

## Start an episode

Decide NEW versus RESUME. Never reset project identity, attempts, or approvals. Read current state once; retain the full configured workflow. Batch missing inputs into one request, check dependencies before expensive steps, and continue unrelated work when one step is blocked. Follow [KB_PLAYBOOK.md](KB_PLAYBOOK.md).

## End an episode

Record lessons with symptom, root cause, remedy, evidence, and limits. Turn them into the smallest general fix in rules or code, replacing obsolete rules, and add regression tests. Write `CLOSEOUT.md` with status, hashes, open obligations, lessons integrated versus proposed, and tests run or `NOT_RUN`. Do not create zip kits: main is the next-episode kit.

## Pointers

- [Channel profile](docs/CHANNEL.md)
- [Kit Builder playbook](KB_PLAYBOOK.md)
- [Handoff specification](HANDOFF_SPEC.md)
- [Toolchain rules](TOOLCHAIN/RULES/)
- [Advisor handoff](docs/ADVISOR_HANDOFF.md)

New advisor? Start at docs/ADVISOR_START.md.

Agent skills: docs/agent-skills/.
