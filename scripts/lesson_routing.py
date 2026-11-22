#!/usr/bin/env python3
"""Lesson routing — one source (audit 2026-11-22, item Q).

`scripts/stage_preflight.py`'s LESSONS dict is the single source
for which recorded lessons route to which gate. Two other places
used to be hand-copied from it and drifted (L364-L366 were routed
nowhere):

- AGENTS.md's gate table carries each gate's lesson list as the
  trailing "; L307, L310, ..." segment of the gate's row. This
  script REGENERATES those segments from LESSONS (--write) and
  verifies them (--check).
- docs/RUNBOOK.md's friction quick reference carries the same
  sets as prose summaries ("L304 actor order, ..."). Summaries
  need human words, so this script does not invent them: --check
  verifies each gate paragraph's lesson-id set equals the routed
  set and names any lesson lacking a summary line.

Usage: lesson_routing.py --check | --write
Exit 0 when both documents agree with the source.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from stage_preflight import LESSONS

AGENTS = ROOT / 'AGENTS.md'
RUNBOOK = ROOT / 'docs' / 'RUNBOOK.md'


def canonical_list(gate):
    return ', '.join(f'L{n}' for n in LESSONS[gate])


ROW = re.compile(
    r'^(.*\| Gate (\d) — .*?)(; | · )(L[0-9, L]*?[0-9])(\s*\|)$')


def rewrite_agents(text):
    out = []
    for line in text.splitlines():
        match = ROW.match(line)
        if match:
            line = (match.group(1) + match.group(3)
                    + canonical_list(int(match.group(2)))
                    + match.group(5))
        out.append(line)
    return '\n'.join(out) + ('\n' if text.endswith('\n') else '')


def agents_errors(text):
    errors = []
    seen = set()
    for line in text.splitlines():
        match = ROW.match(line)
        if match:
            gate = int(match.group(2))
            seen.add(gate)
            if match.group(4) != canonical_list(gate):
                errors.append(
                    f'AGENTS.md Gate {gate} lesson list differs from '
                    f'stage_preflight.LESSONS: "{match.group(4)}" != '
                    f'"{canonical_list(gate)}" (run lesson_routing.py '
                    '--write)')
    for gate in LESSONS:
        if gate not in seen:
            errors.append(f'AGENTS.md has no Gate {gate} table row')
    return errors


def runbook_errors(text):
    errors = []
    for gate in LESSONS:
        match = re.search(
            rf'^\*\*Gate {gate} — .*?:\*\*(.*?)(?=\n\n|\Z)',
            text, re.M | re.S)
        if not match:
            errors.append(f'RUNBOOK friction reference has no Gate '
                          f'{gate} paragraph')
            continue
        found = {int(n) for n in re.findall(r'L(\d{3})\b',
                                            match.group(1))}
        want = set(LESSONS[gate])
        if found != want:
            errors.append(
                f'RUNBOOK Gate {gate} lesson set differs from '
                f'stage_preflight.LESSONS: missing '
                f'{sorted(want - found)}, extra {sorted(found - want)} '
                '(add a one-line summary per missing lesson)')
    return errors


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv == ['--write']:
        AGENTS.write_text(rewrite_agents(AGENTS.read_text(
            encoding='utf-8')), encoding='utf-8')
        print('AGENTS.md gate lesson lists regenerated from '
              'stage_preflight.LESSONS')
        argv = ['--check']
    if argv != ['--check']:
        print(__doc__)
        return 2
    errors = agents_errors(AGENTS.read_text(encoding='utf-8'))
    errors += runbook_errors(RUNBOOK.read_text(encoding='utf-8'))
    if errors:
        print('LESSON ROUTING: DRIFT')
        for error in errors:
            print('  - ' + error)
        return 1
    print('LESSON ROUTING: OK (AGENTS.md and RUNBOOK match '
          'stage_preflight.LESSONS)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
