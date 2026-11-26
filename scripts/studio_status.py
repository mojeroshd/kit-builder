#!/usr/bin/env python3
"""Record one completed Studio step in a kit project's STUDIO_STATUS.json.

Usage:
  python3 -B scripts/studio_status.py --project <kit project dir> \
      --step render --evidence <release tag or URL> [--sha256 <artifact sha256>]

The record is sealed and bound to the project's run_key; for the
visual_coverage step it is also bound to the current locked draft hash.
It is status evidence for the route view (front_route), never consent.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'TOOLCHAIN/SYSTEM/scripts/python'))
import studio_status


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', required=True)
    parser.add_argument('--step', required=True, choices=studio_status.STEPS)
    parser.add_argument('--evidence', required=True,
                        help='Release tag, URL or ledger path proving the step completed')
    parser.add_argument('--sha256', default='', help='SHA-256 of the step artifact, when one exists')
    args = parser.parse_args(argv)
    root = Path(args.project)
    project = json.loads((root / 'PROJECT.json').read_text())
    run_key = project.get('run_key')
    if not run_key:
        raise ValueError('Project has no run_key; refusing to record unbound status')
    path = root / 'STUDIO_STATUS.json'
    record = json.loads(path.read_text()) if path.is_file() else studio_status.empty(run_key)
    if record.get('run_key') != run_key:
        raise ValueError('Existing STUDIO_STATUS.json is bound to a different run_key; refusing to overwrite')
    draft_sha = ''
    if args.step == 'visual_coverage':
        script = (project.get('authoritative') or {}).get('script')
        if isinstance(script, dict) and script.get('sha256'):
            draft_sha = script['sha256']
        elif isinstance(script, str) and script:
            draft_sha = hashlib.sha256((root / script).read_bytes()).hexdigest()
        else:
            raise ValueError('Project has no authoritative script to bind visual coverage to')
    studio_status.record_step(record, args.step, args.evidence, args.sha256, draft_sha)
    tmp = path.with_suffix('.json.tmp')
    tmp.write_bytes((json.dumps(record, indent=2, sort_keys=True) + '\n').encode("utf-8"))
    tmp.replace(path)
    print('recorded ' + args.step + ' for ' + run_key)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
