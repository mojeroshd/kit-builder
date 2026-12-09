#!/usr/bin/env python3
"""E16 Gate 5 — attempt the full_render stage record, honestly.

The artifact is the box run record (unsigned — the box holds no seal
key). No cold_review / stills_review / attestations are supplied: the
final-film cold review is provider-blocked (INCOMPLETE) this round, so
the F7 binding cannot be satisfied. Whatever the seal answers is
captured verbatim by the caller; a refusal is expected and recorded,
never worked around.
"""
import sys
from pathlib import Path

WT = Path.home() / "workspace/studio-work/kit-wt-e16"
sys.path.insert(0, str(WT / "TOOLCHAIN" / "SYSTEM" / "scripts" / "python"))

from episode_state import record_stage  # noqa: E402

PACKET = WT / "docs/ledger/task/e16-black-friday"
try:
    record_stage(
        PACKET / "episode-state.json",
        "full_render",
        "build/gate5/run-record.json",
        recorded_by="e16-gate5-agent",
    )
    print("RECORD ACCEPTED")
except Exception as exc:  # noqa: BLE001 — the refusal text is the record
    print("RECORD REFUSED:")
    print(str(exc))
