#!/usr/bin/env python3
"""build_samples — the toolchain sample builder
(programme items (e)+(m)): one sample path, atomic when
built, windows from the one implementation in
sample_windows.py, samples cut from the episode's FULL
MIX (measured, never declared).

Usage:
  build_samples.py build --mix MIX.wav --mix-sha256 HEX
      --narration NARRATION.wav --narration-sha256 HEX
      --cues CUES.json --out-dir DIR
      [--window-video LABEL=PATH ... | --project PILOT]
      [--samples-name NAME] [--manifest-name NAME]
      [--duration S] [--shotlist SHOTLIST.json]
      [--record SCENE-SAMPLE-RECORD.json]
  build_samples.py verify --out-dir DIR
      [--manifest-name NAME]

Core logic: TOOLCHAIN/SYSTEM/scripts/python/
build_samples.py (+ sample_windows.py). Exit: 0 OK,
1 FAIL/refusal, 3 INCOMPLETE.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]
                       / 'TOOLCHAIN/SYSTEM/scripts/python'))
import build_samples as B  # noqa: E402

if __name__ == '__main__':
    sys.exit(B.main())
