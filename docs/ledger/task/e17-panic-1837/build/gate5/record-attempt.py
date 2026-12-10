#!/usr/bin/env python3
"""E17 Gate 5 — attempt the full_render stage record, honestly.

The artifact is the Actions run record (unsigned — the runner holds
no seal key). No cold_review is supplied: the final-film cold review
runs from the durable 480p copy on the coordinator's browser route
and has not run yet, so the F7 binding cannot be satisfied. Whatever
the seal answers is captured verbatim by the caller; a refusal is
expected and recorded, never worked around.
"""
import sys
from pathlib import Path

WT = Path.home() / "workspace/studio-work/kit-wt-e17"
sys.path.insert(0, str(WT / "TOOLCHAIN" / "SYSTEM" / "scripts" / "python"))

from episode_state import record_stage  # noqa: E402

PACKET = WT / "docs/ledger/task/e17-panic-1837"
try:
    record_stage(
        PACKET / "episode-state.json",
        "full_render",
        "build/gate5/run-record.json",
        recorded_by="e17-gate5-agent",
    )
    print("RECORD ACCEPTED")
except Exception as exc:  # noqa: BLE001 — the refusal text is the record
    print("RECORD REFUSED:")
    print(str(exc))
