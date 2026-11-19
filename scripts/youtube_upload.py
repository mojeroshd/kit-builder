#!/usr/bin/env python3
"""CLI wrapper for the YouTube private-draft uploader.

The implementation lives in TOOLCHAIN/SYSTEM/scripts/python/youtube_upload.py
(standard library only). See docs/RUNBOOK.md, section "YouTube private-draft
upload", for the step-by-step procedure.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "TOOLCHAIN" / "SYSTEM" / "scripts" / "python"))

from youtube_upload import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
