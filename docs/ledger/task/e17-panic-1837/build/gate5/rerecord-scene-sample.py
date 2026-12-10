#!/usr/bin/env python3
"""E17 Gate 5 — scene_sample amendment re-record.

Gate 4 ran still_preflight WITHOUT --data, so the sealed preflight
record carries data_sha256 = null and the render gate refuses it
(render_chunks: "preflight record binds no data_sha256"). The record
was re-derived with --data bound to the sealed pilot data.json
(sha256 a6d48974… == the packaged data). Every layer verdict and
every advisory finding is byte-identical to the sealed record; only
created / receipt.run_id / data_sha256 / record_sha256 changed.

This re-records scene_sample with the SAME attestations and factual
review as the original seal, binding the amended preflight record.
"""
import sys
from pathlib import Path

WT = Path.home() / "workspace/studio-work/kit-wt-e17"
sys.path.insert(0, str(WT / "TOOLCHAIN" / "SYSTEM" / "scripts" / "python"))

from episode_state import record_stage  # noqa: E402

PACKET = WT / "docs/ledger/task/e17-panic-1837"
ATTEST = [{"rule": r, "status": "done"} for r in
          ("D1", "D2", "D3", "D4", "D5", "D7", "D8", "D9", "D10", "D11")]
FACTUAL = {
    "file_sha256": "6af391c44579656e0ced9ce2f4ab8aa5c887fbf2cc3ab39c4a7953af55a36a9f",
    "routes": [
        "fresh-eyes factual pass (D16) over the delivered sample windows and the rendered stills, against the locked narration, the claim ledger, the series catalogue and the pool; credit-hold triage verified on re-rendered stills"
    ],
    "triage_ref": "gate4-factual-pass.md",
    "triage_sha256": "9e0eda4391bf2a926c2c970828e26e3749d488a851502c5499bcfb7e19c8c8af",
}
try:
    record_stage(
        PACKET / "episode-state.json",
        "scene_sample",
        "build/scene-sample-record.json",
        recorded_by="e17-gate5-agent",
        attestations=ATTEST,
        factual_review=FACTUAL,
        preflight="build/preflight-record.json",
    )
    print("RECORD ACCEPTED")
except Exception as exc:  # noqa: BLE001 — the refusal text is the record
    print("RECORD REFUSED:")
    print(str(exc))
