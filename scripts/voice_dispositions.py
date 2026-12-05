#!/usr/bin/env python3
"""voice_dispositions — record a take's disposition
once in the TTS journal and render the repair log from
it (programme item (d)).

Usage:
  voice_dispositions.py adjudicate --work DIR --take r3
      --verdict defective
      --defect 'locus|expected|heard|proof' [--basis T]
  voice_dispositions.py adjudicate --work DIR --take r12
      --verdict accepted --basis TEXT
  voice_dispositions.py render --work DIR [--out FILE]

Core logic: TOOLCHAIN/SYSTEM/scripts/python/
voice_dispositions.py. The journal (tts-journal.jsonl)
is the source; the repair log in the voice record is a
rendering of it, never re-typed.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]
                       / 'TOOLCHAIN/SYSTEM/scripts/python'))
import voice_dispositions as D  # noqa: E402

if __name__ == '__main__':
    sys.exit(D.main())
