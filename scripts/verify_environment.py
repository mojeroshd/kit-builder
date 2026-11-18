#!/usr/bin/env python3
"""Verify this sandbox against scripts/environment-manifest.json (audit 01, F3).

Checks only; installs nothing and fetches nothing. Exit 0 means every recorded
requirement holds for the interpreter running this script.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / 'scripts/environment-manifest.json'
sys.path.insert(0, str(ROOT / 'TOOLCHAIN/SYSTEM/scripts/python'))
from front_test_environment import probe_python_dependencies


def check(ok, label, detail=''):
    print(('PASS' if ok else 'FAIL') + ': ' + label + ((' — ' + detail) if detail else ''))
    return bool(ok)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--deps', default=str(ROOT / 'test-deps'),
                        help='Dependency directory (default: the repo test-deps link)')
    args = parser.parse_args(argv)
    manifest = json.loads(MANIFEST.read_text())
    results = []

    want = manifest['python']['required_version']
    got = list(sys.version_info[:2])
    results.append(check(got == want, 'python version',
                         f'running {got[0]}.{got[1]}, manifest requires {want[0]}.{want[1]}'))

    for name, spec in manifest['binaries'].items():
        path = shutil.which(name)
        ok = path is not None
        detail = path or 'not on PATH'
        if ok and name == 'node':
            version = subprocess.run(['node', '--version'], capture_output=True, text=True).stdout.strip()
            major = int(version.lstrip('v').split('.')[0])
            ok = major >= 22
            detail = version + ' (manifest: ' + spec + ')'
        results.append(check(ok, 'binary ' + name, detail))

    deps_spec = manifest['python_dependencies']
    lock = ROOT / deps_spec['lock']
    digest = hashlib.sha256(lock.read_bytes()).hexdigest()
    results.append(check(digest == deps_spec['lock_sha256'], 'requirements lock pin',
                         'sha256 ' + digest[:12] + '… vs manifest ' + deps_spec['lock_sha256'][:12] + '…'))

    deps = Path(args.deps)
    if deps.is_dir():
        expected = [line.strip() for line in lock.read_text().splitlines()
                    if line.strip() and not line.lstrip().startswith('#')] + list(deps_spec['extras'])
        with tempfile.TemporaryDirectory(prefix='verify-env-') as td:
            probe = probe_python_dependencies(ROOT / 'TOOLCHAIN', Path(td),
                                              dependency_dir=deps, expected=expected)
        detail = 'all lock + extras distributions match name, version and location'
        if probe.returncode != 0:
            detail = ((probe.stdout or '') + (probe.stderr or '')).strip().splitlines()
            detail = detail[-1] if detail else 'probe failed without output'
        results.append(check(probe.returncode == 0, 'python dependencies', detail))
    else:
        results.append(check(False, 'python dependencies', 'deps dir missing: ' + str(deps)))

    if os.name == 'posix':
        results.append(check(os.geteuid() != 0, 'non-root test user',
                             'owner verification refuses euid 0; run the suites as a non-root user'))

    print('environment: ' + ('PASS' if all(results) else 'FAIL'))
    return 0 if all(results) else 1


if __name__ == '__main__':
    raise SystemExit(main())
