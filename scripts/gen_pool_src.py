#!/usr/bin/env python3
"""Shim: the promoted pool generator's apply path lives
in TOOLCHAIN/SYSTEM/scripts/python/episode_build.py
(v2.11 — Batch 2's pool_src contract + the Batch 9
runtime-copy adoption). This file only puts that
directory on the path and delegates.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]
                       / "TOOLCHAIN" / "SYSTEM" / "scripts"
                       / "python"))

from episode_build import gen_pool_src_main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(gen_pool_src_main())
