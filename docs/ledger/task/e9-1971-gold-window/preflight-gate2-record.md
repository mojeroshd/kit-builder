# Gate 2 preflight record — e9-1971-gold-window

Command (AGENTS.md, ledger packet form):

```sh
PYTHONUSERBASE=/data/journal-python python3 -B scripts/stage_preflight.py \
  --gate 2 --packet docs/ledger/task/e9-1971-gold-window --review-ready
```

Run 2026-11-24 in worktree `kit-wt-e9topic` (branch task/e9-topic).

## Run history

1. First runs BLOCKED on environment, in order: `/data/journal-python`
   missing (created; `scripts/bootstrap_sandbox.py` itself cannot complete
   on this VM — it requires Python 3.13, the VM ships 3.12.3 — and the
   preflight runs correctly under 3.12 once the PYTHONUSERBASE directory
   exists); then `--packet requires Gate 2 --review-ready` (flag added per
   AGENTS.md).
2. Then BLOCKED on a packet-completeness defect, legitimately flagged:
   `No competitor comparison record in packet (comparison.md/comparison.json)
   and no comparison-waiver.md`. The packet's comparison record of record is
   the sealed `01_COMPARISON.md`, with transcripts preserved under
   `comparison/`; the preflight checks the `comparison.md` + `transcripts/`
   layout. Fix (no sealed artifact edited): added `comparison.md`, a layout
   note binding the sealed record by its SHA-256 and listing the three
   transcript digests, and byte-identical transcript copies under
   `transcripts/` (digests verified identical to the sealed record).
3. Final run: **exit 0**. Key output lines:

```text
Competitor comparison record binds 3 transcript(s) by SHA-256: .../e9-1971-gold-window/comparison.md
Episode state: topic=recorded, comparison=recorded, text_lock=missing, voice=missing, scene_sample=missing, full_render=missing, final_package=missing.
```

(Remainder of the output is the standard routed-lessons dump for Gate 2.)
The preflight is diagnostic only; it is not consent and not a quality
verdict.
