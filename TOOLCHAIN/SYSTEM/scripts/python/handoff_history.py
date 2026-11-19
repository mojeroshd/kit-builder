"""Independent, fail-closed comparison with the pinned historical K25 sample.

This checks regression evidence, not production verifier exceptions or approval.
"""
import hashlib
import json
from pathlib import Path
import zipfile

OLD_SHA256 = '6d5eaecc9a5d4065d222d8ad2f6347e45f8da66e48a583b8c242620db22bf2f2'


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def json_diff(before, after, path=''):
    if isinstance(before, dict) and isinstance(after, dict):
        result = []
        for key in sorted(before.keys() | after.keys()):
            pointer = path + '/' + key.replace('~', '~0').replace('/', '~1')
            if key not in before or key not in after:
                result.append({'path': pointer, 'old': before.get(key), 'new': after.get(key)})
            else:
                result.extend(json_diff(before[key], after[key], pointer))
        return result
    return [] if before == after else [{'path': path, 'old': before, 'new': after}]


def compare(old_archive, new_archive, ledger_path):
    if digest(Path(old_archive).read_bytes()) != OLD_SHA256:
        raise ValueError('Historical K25 archive does not match its pinned SHA-256')
    with zipfile.ZipFile(old_archive) as old, zipfile.ZipFile(new_archive) as new:
        names = sorted(old.namelist())
        if len(set(names)) != len(names) or sorted(new.namelist()) != names:
            raise ValueError('Handoff entry membership changed')
        rows = []
        for name in names:
            before, after = old.read(name), new.read(name)
            rows.append({'name': name, 'old_bytes': len(before), 'new_bytes': len(after),
                         'old_sha256': digest(before), 'new_sha256': digest(after),
                         'byte_identical': before == after})
        changed = {r['name'] for r in rows if not r['byte_identical']}
        if changed != {'README.md', 'manifest.json'}:
            raise ValueError('Undocumented entry changes: ' + repr(changed))
        before, after = json.loads(old.read('manifest.json')), json.loads(new.read('manifest.json'))
        differences = json_diff(before, after)
        # Documented differences (docs/BASELINES.md standard, clause (b)):
        # the README entry, the bundle fingerprint, and producer.source_sha256
        # (added 2026-11-19 when the owner-approved stage gate changed one
        # fingerprinted producer source; see the dated BASELINES.md record).
        allowed = {'/files/README.md/bytes', '/files/README.md/sha256', '/input_fingerprint',
                   '/producer/source_sha256'}
        if {r['path'] for r in differences} != allowed:
            raise ValueError('Undocumented manifest changes: ' + repr(differences))
        # A differing producer source hash is documented only when it is the
        # hash of the actual current producer sources (the same nine files
        # and canonical form front_handoff_v2.assemble binds); anything else
        # is an undocumented manifest change.
        code_root = Path(__file__).resolve().parents[3]
        code_names = ['SYSTEM/scripts/python/' + name for name in
                      ('front_handoff_v2.py', 'directing_inputs.py', 'audioflow/spoken.py',
                       'audioflow/tolerant.py', 'front_text.py', 'handoff_contract.py',
                       'script_locks.py', 'adaptive_duration.py', 'production/parse.py')]
        encoded_sources = (json.dumps(
            {name: digest((code_root / name).read_bytes()) for name in code_names},
            ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
        if after['producer']['source_sha256'] != digest(encoded_sources):
            raise ValueError('Undocumented manifest change: /producer/source_sha256 '
                             'does not match the current producer sources')
        # Read and hash actual new entries; do not trust the manifest's hashes.
        for name, metadata in after['files'].items():
            raw = new.read(name)
            if metadata != {'bytes': len(raw), 'sha256': digest(raw)}:
                raise ValueError('New entry metadata mismatch: ' + name)
        inputs = {'schema': after['schema'], 'inputs': after['inputs'],
                  'schemas': {n: digest(new.read(n)) for n in names if n.startswith('schema/')},
                  'readme': digest(new.read('README.md')), 'producer': after['producer'],
                  'ledger_path': ledger_path}
        encoded = (json.dumps(inputs, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
        fingerprint = digest(encoded)
        if fingerprint != after['input_fingerprint']:
            raise ValueError('Independently recomputed bundle fingerprint does not match')
    return {'status': 'PASS', 'entries': rows, 'manifest_diff': differences,
            'independent_fingerprint': fingerprint, 'fingerprint_matches': True,
            'old_zip_sha256': OLD_SHA256, 'new_zip_sha256': digest(Path(new_archive).read_bytes())}
