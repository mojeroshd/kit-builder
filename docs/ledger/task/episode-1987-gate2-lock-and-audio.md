# Real Episode 1 — Gate 2 Text Lock and Gate 3 listening packet

## Scope and authority

Kit Builder only. The owner approved Gate 2 in the actual standalone message recorded in [DECISIONS](../../DECISIONS.md#2026-11-13--1987-gate-2-packet-approval); its exact bytes are `تایید`. The approval covers the shown packet and bounded free-tier audio/ASR, not listening acceptance, private handoff, Studio clearance, paid services, automatic retries or public publication. Standing duration and C40 remain in force. The CROWDED topic remains an authorized editorial test, not a demand pass.

## Recorded work

- Current project `/vercel/sandbox/data/projects/episode-1987`, original epoch `6eebbe714cdab46deaf0537f6df238bc6bd5f0a70dcd5a8cec42ac22e60a8225`; preserve the valid live project. The approved r3 packet is `3aab5d481d1f2a3313e92e3ded9e5376a9d5d10b174ebdb074546f75c71dc4d9`. Owner reply file had no trailing newline; review and consent used identical actual bytes and chat intent. Owner attestation `80ed988204c2eb6bebffae3a8ccb50e7d096ea33150d72e29f1af94b4756b0be`; Text Lock receipt `d9c73a70246d0b59dd85d91640405ef5a212184d04437e66e697008980888121`; locked script `c0517c3ab6efec6559d1594d7ebd68a381df263a75d25dc8f836e89ad2024fcb`, 96 shots; consent `a60bd1fc395c636779855e7d4d8f73f58465513679a366e6d10e9830c7b8d141`.
- No-cost Gemini and Groq model-list checks each returned HTTP 200 and listed the selected model. This does not establish account billing status or remaining quota. Audio plan `38f583d2853d066a07d9bbacf57896ebfd4419bf35c9e0e83bb5aa206000b30b` had free-only, no retry, max one Gemini synthesis request and ten Groq ASR requests. The actual run made one Gemini TTS HTTP 200 and one Groq Whisper ASR HTTP 200; no automatic retries. Alignment is `PASS_WITH_WARNINGS`, 99.42% token coverage and 1,520/1,529 original script words matched. Mechanical alignment is not proof of a listening pass.
- Master WAV SHA-256 `b490c29b856c307bd74dd894ab8290e2f8d80d56f9c947a1f27894a39fc53377`; measured duration 627.32 seconds (10:27.32), 27.32 seconds above the standing 10-minute upper target. Per the task, do not rewrite the approved narration solely to fit. The agent did not listen to the audio; actual pronunciation, pacing and quality remain owner-review questions.
- Current `v31-listening prepare` packet `fc90a869733fd9efc98f988e19fde34bff85c2369028ec2f51d7159e26c0c006` has 15 checkpoints and 10 proposed word-start projections; the projections are estimates for private handoff only, not measurements or owner-approved changes. No listening confirmation or handoff was run. Under K26 one impossible ASR word timestamp (`state`, index 1440, start 591.07, end 591.82996) was excluded for preceding-kept start-order violation; zero after-audio words excluded. One shot-start anchor is unmatched (B7_C6). Original raw timing and master remain unchanged.
- **Checkpoint defect:** CP02 says `00:00.0`, `B5_C1`, `EXTRA_HEARD_WORD` and `MIDDLE`, but the actual aligned B5_C1 shot starts at 313.22998 s and the extra-heard `More` is at 314.38–314.54 s. For human review, inspect the separate approximate reference around 05:13–05:15; it is not an edit to the packet or an actual listening finding. Root cause visible in `audioflow/tolerant_v3.py`: short extra-heard warnings lack a time field, the checkpoint builder defaults missing time to zero, and the fixed middle marker merges by shot. This makes the generated CP02 timestamp unreliable. Do not silently claim this checkpoint is correct, mutate the sealed packet or approve it for the owner. Code fix and revalidation are not part of this task.
- Owner actual listening/approval remains pending; packet readiness is mechanical. Asset availability and legal clearance belong to Studio and remain unchecked. No full render or public publication.

## Private recovery

[Private prerelease](https://github.com/mojeroshd/kit-builder/releases/tag/project-RUN-20261113-first-real-episode-1987-e1) was checked as private, each name checked absent, uploaded once, freshly re-downloaded and byte-compared and SHA-256-verified; no checkpoints, receipts, media or database were committed. CLI transfer HTTP statuses were not exposed. Embedded checkpoint manifest and ZIP integrity validated. Bound research DB `RESEARCH_DB_86d409c69754b0b9bf44.zip` SHA-256 `1147cdd824e138bd9d6128c18d02b98c5d62361e76668d34b4d90546d02bba89` also verified.

| Stage | Asset suffix | SHA-256 |
|---|---|---|
| review | `review_1b0eee805f9167d3.zip` | `1318beda11feaf291cd6312756d70c9e2e54b11a833d62943f72b7efc822e1c0` |
| text-lock | `text-lock_c2b6ddf150806c88.zip` | `61339b72bc906646e631bcc3f691457d7a7df469db816a55d1fe6ea2178b1e6b` |
| consent | `text-lock_b36271e026319c17.zip` | `d098bc6fc54525e78f0f3665e962dab59a232b195ada423fd555e2f8be1a065b` |
| audio export | `audio_629cd3045049533f.zip` | `fb9abd4251c818efa38205286d7040c2ac772ef37cd5f7f1ea55806be9ade724` |
| audio plan | `audio_c5094f2d60ad9ea5.zip` | `b442c9715db6b53e3461513ad02349c1a964a3070121d6a81ac3f02c0c6e1b25` |
| completed audio | `audio_d2d45443a83785f4.zip` | `ef99a98d3b483cad664254b1841c15eeb9fd499f73bea58225ece1a3c4d3c1ee` |
| timing / current listening packet | `timing_24ae7a970a22b58d.zip` | `0430fa786a36d6564a6703d834bf1b6e7bf84f91da0f61b0bdc339ef8b5b6440` |

Each suffix is prefixed `CHECKPOINT_FRONT_RUN-20261113-first-real-episode-1987-e1_`.

## Tests and C40

- `python3 -B TOOLCHAIN/tests/test_rules_docs.py`: 12 tests, 0 failures, 0 errors; rerun after this final ledger change.
- `python3 -B TOOLCHAIN/run.py test`: exit 0, 873 tests, 0 failures, 0 errors, 0 skipped, 37/37 suites passed; document-only handoff comparison PASS with `EXPORTED_WITH_GAPS`, one gap. This is not this episode's listening acceptance or private handoff.
- `python3 -B TOOLCHAIN/run.py test --extended`: same-main baseline `adfb0abb2e6ae6de20ac2d478c7c85d6099aaa4c` and task both exit 1, each 1,531 tests, 2 failures, 88 errors, 0 skipped. Exact suite/failure-or-error/test identity comparison, including import/suite errors: baseline 90 identities, task 90, **0 new, 0 removed**. This is existing extended debt, not a clean pass.
- Task-specific review, Text Lock, audio export, witnessed plan/run and listening-packet preparation succeeded mechanically; the CP02 timestamp defect and owner listening remain open. `git diff --check` must pass immediately before commit/merge. No packet or producer was silently altered.

## Resume here

Deliver the WAV and every generated checkpoint, the CP02 mismatch and separate approximate actual-shot location, the excluded K26 word, all 10 proposed word-start projections, 10:27.32 duration and the exact RUNBOOK Gate 3 question for packet `fc90a869733fd9efc98f988e19fde34bff85c2369028ec2f51d7159e26c0c006`. Ask the owner to listen; a yes would cover all presented checkpoints, disclosed projections for private handoff only, and private export. The owner may instead report a failed point or request correction. Do not run `v31-listening confirm` or `handoff-v31` until a real scoped owner response; do not infer all-pass. If the sandbox resets, reattach `Token-Github.txt` for private recovery, verify and restore the latest timing archive and bound DB, then follow new-epoch receipt/consent and packet rules; do not carry an old acceptance forward. Through the immediate listening stop no Gemini or Groq key is needed, and no further provider call is authorized. Preserve all gates and never infer public publication.
