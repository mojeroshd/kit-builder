#!/usr/bin/env python3
"""CLI wrapper for the Gemini machine-QC tool.

The implementation lives in TOOLCHAIN/SYSTEM/scripts/python/gemini_qc.py
(standard library only). See docs/RUNBOOK.md, section "Gemini machine QC",
for the step-by-step procedure.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "TOOLCHAIN" / "SYSTEM" / "scripts" / "python"))

from gemini_qc import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
