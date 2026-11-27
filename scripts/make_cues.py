#!/usr/bin/env python3
"""Shim: the library cue builder lives in
TOOLCHAIN/SYSTEM/scripts/python/episode_build.py
(v2.11, Class J — promoted from the per-episode runtime
copies). This file only puts that directory on the path
and delegates, the scripts/gemini_qc.py pattern.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]
                       / "TOOLCHAIN" / "SYSTEM" / "scripts"
                       / "python"))

from episode_build import make_cues_main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(make_cues_main())
