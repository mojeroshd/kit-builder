#!/usr/bin/env python3
"""Episode state record CLI (owner decision, 2026-11-19).

Usage:
  episode_state.py record STATE STAGE ARTIFACT --by WHO [--date YYYY-MM-DD]
  episode_state.py verify STATE TRANSITION   (text_lock|voice|full_render|final_package)
  episode_state.py status STATE
Core logic: TOOLCHAIN/SYSTEM/scripts/python/episode_state.py.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]
                       / 'TOOLCHAIN/SYSTEM/scripts/python'))
import episode_state as E


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('record')
    r.add_argument('state')
    r.add_argument('stage', choices=E.STAGES)
    r.add_argument('artifact')
    r.add_argument('--by', required=True)
    r.add_argument('--date')
    v = sub.add_parser('verify')
    v.add_argument('state')
    v.add_argument('transition', choices=E.TRANSITIONS)
    s = sub.add_parser('status')
    s.add_argument('state')
    a = parser.parse_args(argv)
    try:
        if a.cmd == 'record':
            rec = E.record_stage(a.state, a.stage, a.artifact, a.by, a.date)
            print('Recorded stage ' + a.stage + ': ' + rec['stages'][a.stage]['sha256'])
        elif a.cmd == 'verify':
            prev = E.verify_previous(a.state, a.transition)
            print('Stage gate OK: ' + a.transition + ' may run; previous stage ' +
                  prev + ' is recorded and intact.')
        else:
            for stage, state in E.status(a.state).items():
                print(stage + ': ' + state)
        return 0
    except ValueError as exc:
        print('BLOCKED: ' + str(exc), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
