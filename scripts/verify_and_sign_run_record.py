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
import importlib.util
import sys
from pathlib import Path

_core = (Path(__file__).resolve().parents[1]
         / 'TOOLCHAIN/SYSTEM/scripts/python'
         / 'verify_and_sign_run_record.py')
sys.path.insert(0, str(_core.parent))
_spec = importlib.util.spec_from_file_location(
    '_verify_and_sign_core', _core)
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)
verify_and_sign = B.verify_and_sign
main = B.main

if __name__ == '__main__':
    sys.exit(B.main())
