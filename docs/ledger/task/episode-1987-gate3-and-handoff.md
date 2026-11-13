# Real Episode 1 — Gate 3 acceptance and private Studio handoff

## Scope and owner decision

Kit Builder only. After seeing the master, all 15 listening checkpoints, the CP02 zero-timestamp defect and alternative approximate location, the ten proposed handoff-only projections and the 10:27.32 duration, the owner gave the actual standalone reply `تایید`; see [DECISIONS](../../DECISIONS.md#2026-11-13--1987-gate-3-listening-and-private-handoff-approval). The private, exact-byte reply had no trailing newline. Approval covers listening and the disclosed private v3.1 handoff only; the agent did not independently listen. No provider call, visual clearance, Studio render or public publication is implied. The owner-authorized CROWDED editorial test remains distinct from a demand pass.

## Acceptance and export

- The live project `/vercel/sandbox/data/projects/episode-1987` remained valid in epoch `6eebbe714cdab46deaf0537f6df238bc6bd5f0a70dcd5a8cec42ac22e60a8225`; no restore. Packet SHA-256 `fc90a869733fd9efc98f988e19fde34bff85c2369028ec2f51d7159e26c0c006`. `front consent` used the actual reply, same current-chat reference, quota 0. `front v31-listening confirm` generated receipt `3078d4d47fa187506afc2e3506ff9187747769981b5d46939f4242b43b85e9e0`; actual receipt readback matches reply and packet, with 15 recorded PASS answers. This records the owner decision, not an agent listening observation.
- The disclosed CP02 packet timestamp is still wrong: `00:00.0` versus B5_C1 start 313.22998 s and extra-heard word 314.38–314.54 s. The user saw this before approval; no packet, verifier or `tolerant_v3.py` bytes were altered. Root-cause follow-up is in [PROJECT Backlog](../../../PROJECT.md#backlog). K26 excluded the impossible `state` word timestamp and raw audio/timing were retained; handoff-only word starts are estimated, not measured exact boundaries. Details: [prior audio ledger](episode-1987-gate2-lock-and-audio.md#recorded-work).
- `front handoff-v31` to a fresh nonexistent path returned `EXPORTED_WITH_GAPS`, 9 files, 96 shots, 10 disclosed owner-approved handoff-only word-start projections, directing inputs PASS. ZIP `HANDOFF_V31.zip`: 30,506,521 bytes, SHA-256 `4585a5875f2fab0fc6d2d66df184cf31659ee6ec4e5e4c42a044ba2942892211`; `CHECKSUMS.sha256`: 82 bytes, SHA-256 `e65274bad337b6a5d45311798a24da702902c3f083ac760fa41c305b5a4e62b1`. `front_handoff_verify.py verify`, `sha256sum -c` and ZIP integrity passed.
- Producer pin `e4dfe9a15b5c3c7d27372bdba95b7ba4b4fd1559` has the [baseline](../../BASELINES.md#1987-black-monday-e1-v31-handoff). Repository private `true`, release HTTP 404 and remote tag absent were checked before creating [private prerelease](https://github.com/mojeroshd/kit-builder/releases/tag/1987-black-monday-e1-handoff-v31) at that pin; assets were initially empty. Both assets uploaded once and re-downloaded byte-identical; their release SHA-256 digests match. Tag resolves to the producer pin. Asset transfer HTTP codes were not exposed by the CLI.
- [HANDOFF_SPEC](../../../HANDOFF_SPEC.md#consumer-verification) now names this tag, pin, baseline and expected result. A fresh full clone was bootstrapped using the official helper, checked out at the producer pin and tag-verified; the updated specification's release-download and verify blocks ran against a newly downloaded byte-identical ZIP and printed `PASS: baseline matches docs/BASELINES.md; 9 files, 96 shots, 10 gaps; EXPORTED_WITH_GAPS`. Clone authorization used the official bootstrap helper rather than the specification's direct Git command, respecting this session's credential constraint.
- Local processing first mishandled `gh api --include`'s 404 formatting; recorded response was `HTTP/2.0 404 Not Found` with `gh: Not Found (HTTP 404)`. No request was repeated; the existing response was inspected and the absent tag separately checked before creation. Friction search for the exact 404 found no match.

## Private recovery

[Project prerelease](https://github.com/mojeroshd/kit-builder/releases/tag/project-RUN-20261113-first-real-episode-1987-e1) privacy and asset absence were checked; each archive was uploaded once and freshly downloaded byte-identical, with ZIP integrity verified. The bound DB `RESEARCH_DB_86d409c69754b0b9bf44.zip`, SHA-256 `1147cdd824e138bd9d6128c18d02b98c5d62361e76668d34b4d90546d02bba89`, was also verified. The checkpoint filenames share prefix `CHECKPOINT_FRONT_RUN-20261113-first-real-episode-1987-e1_`.

| State | Asset suffix | SHA-256 |
| --- | --- | --- |
| Actual reply | `timing_26b52e5e39301455.zip` | `a8f2ace294573adeed8cf7b73be09281343dd1620cfed7ded533263adbde7b39` |
| Accepted listening | `timing_0ec32b82019abf69.zip` | `3352115562722325a48c3ec00e65c9bd60d1c97170f4bb7f67ae5511a083b007` |
| Handoff, latest | `handoff_a8b1e37c06b01e58.zip` | `f520783d314ae6927e863b4a566d626b397de5e4b9129c0d892a1d5569c9df96` |

A bounded in-memory scan checked the three new checkpoint ZIPs and handoff ZIP against the available supplied credentials across 652 direct members, without logging credential values; nested archives were not expanded, so this is not universal proof. No checkpoint, database, receipt or media was committed to Git.

## Tests and C40

- `python3 -B TOOLCHAIN/tests/test_rules_docs.py`: 12 tests, 0 failures, 0 errors; rerun after this final ledger edit.
- `python3 -B TOOLCHAIN/run.py test`: exit 0, 873 tests, 0 failures, 0 errors, 0 skipped, 37/37 suites; historical document-only handoff comparison PASS with `EXPORTED_WITH_GAPS`, one gap. This is separate from this episode's private handoff verification.
- `python3 -B TOOLCHAIN/run.py test --extended`: same-main baseline `c4e803cc501ce94a36b9703f18c878e3050aadac` and task both exit 1; each ran 1,531 tests, 2 failures, 88 errors, 0 skipped. Exact suite/failure-or-error/test identity comparison including import/suite errors: baseline 90, task 90, **0 new, 0 removed**. These are existing extended debt, not a clean pass.
- The receipt, export, independent ZIP/checksum verifier, re-download and fresh-clone consumer checks passed as described above. `git diff --check` must pass before commit and merge. The CP02 defect remains visible, with no producer fix claimed.

## Resume here

The private handoff is available to Studio at release `1987-black-monday-e1-handoff-v31`, producer `e4dfe9a15b5c3c7d27372bdba95b7ba4b4fd1559`; verify using the full pinned clone and [HANDOFF_SPEC](../../../HANDOFF_SPEC.md#consumer-verification). Studio owns imagery availability and rights clearance, visuals and subsequent gates. The owner accepted the disclosed listening scope, not a final render or public publication. The 10:27.32 duration, CP02 display defect, K26 exclusion and ten estimated projections remain disclosed. The prior corrected Studio sample separately awaits its own review. For recovery in a new sandbox, retain/re-supply the owner `Token-Github.txt` through the next private recovery and verification stop; no Gemini or Groq keys are needed. Do not restore the valid live project; if a restore is genuinely needed, verify the latest handoff checkpoint and bound DB above and follow the fresh-epoch receipt and consent rules. For a future authorized full render, follow the three 20-second 960x540 samples and all Studio gates first. No public publication is authorized.
