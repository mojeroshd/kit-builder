#!/usr/bin/env python3
"""pronounceability_lint — advisory pre-lock lint of a
narration text for the measured TTS garble loci
(programme item (d)).

Usage:
  pronounceability_lint.py --narration NARRATION.md
      [--figures spoken-figures.json] [--report OUT.json]

Core logic: TOOLCHAIN/SYSTEM/scripts/python/
pronounceability_lint.py. The lint ADVISES at the
Gate 2 -> Gate 3 boundary: exit 0 means the lint ran
(findings are recorded rewrites to make before lock,
never a failure); exit 2 means the lint could not run.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]
                       / 'TOOLCHAIN/SYSTEM/scripts/python'))
import pronounceability_lint as L  # noqa: E402

if __name__ == '__main__':
    sys.exit(L.main())
