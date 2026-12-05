#!/usr/bin/env python3
"""verify-and-sign-run-record — verify a remote
(unsigned) run record against its film locally and sign
it with the local seal key (programme item (b)).

Usage:
  verify_and_sign_run_record.py --run-record RECORD
      --film FINAL.mp4 --packet PACKET_DIR
      [--episode-record EPISODE_STATE.json]

Core logic: TOOLCHAIN/SYSTEM/scripts/python/
verify_and_sign_run_record.py — the verification is the
episode seal's own (episode_state), reused, never
re-implemented; every refusal names its reason and
nothing is written on a refusal.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]
                       / 'TOOLCHAIN/SYSTEM/scripts/python'))
import verify_and_sign_run_record as B  # noqa: E402

if __name__ == '__main__':
    sys.exit(B.main())
