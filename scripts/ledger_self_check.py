#!/usr/bin/env python3
"""CI ledger sweep: closed summaries + open packets.

Red-team 2026-12-11: the old sweep found 0
episode-state.json after the prune and passed green
checking nothing. This verifies every closed summary
(hash, catalogue, archive tag + manifest bytes) and
every open packet record, and fails when closed
packets exist but zero checks ran."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'TOOLCHAIN/SYSTEM/scripts/python'))
import episode_state as E


def main():
    closed = json.loads(
        (ROOT / 'docs/ledger/closed-packets.json')
        .read_text(encoding='utf-8'))['closed']
    errors = E.closed_packet_proof_errors(closed, root=ROOT)
    total = len(closed)
    open_records = sorted((ROOT / 'docs/ledger').rglob(
        'episode-state.json'))
    for rec in open_records:
        try:
            stages = json.loads(rec.read_text(
                encoding='utf-8')).get('stages') or {}
        except ValueError:
            stages = {}
        for stage in stages:
            total += 1
            try:
                E.verify_stage(rec, stage)
            except Exception as exc:  # noqa: BLE001
                errors.append(f'{rec} {stage}: {exc}')
    print(f'ledger self-check: {total} checks '
          f'({len(closed)} closed summaries, '
          f'{len(open_records)} open records), '
          f'{len(errors)} failures')
    for e in errors:
        print('::error::' + e)
    if closed and total == 0:
        print('::error::closed packets exist but zero '
              'checks ran — vacuous sweep')
        return 1
    return 1 if errors else 0


if __name__ == '__main__':
    raise SystemExit(main())
