"""Fail-closed, offline verification of the Phase 1 research recipe only."""
import hashlib
import importlib.metadata as metadata
import re
from pathlib import Path
from front_common import ROOT, encode, safe, sha

LOCK_SHA256 = '8b9f53e01b872be03816df15174ad3566dedfc237a4f86eeda1e1fe835b4753f'
RESEARCH_SHA256 = '997c03a3a79b012e17e56d618beb8bd2e53dc8e5bb49cf684f6fe08290201b5d'

def verify(root=ROOT):
    root = Path(root).resolve()
    raw = safe(root, 'SYSTEM/config/shared/front-requirements.lock').read_bytes()
    if hashlib.sha256(raw).hexdigest() != LOCK_SHA256:
        raise ValueError('Phase 1 requirements lock changed; stop and review')
    rows = []
    for line in raw.decode('utf-8').splitlines():
        if not line or line.startswith('#'):
            continue
        match = re.fullmatch(r'([A-Za-z0-9_.-]+)==([A-Za-z0-9_.+-]+)', line)
        if not match:
            raise ValueError('Invalid Phase 1 requirement pin')
        name, expected = match.groups()
        try:
            actual = metadata.version(name)
        except metadata.PackageNotFoundError as exc:
            raise ValueError('Phase 1 dependency missing: ' + name) from exc
        if actual != expected:
            raise ValueError('Phase 1 dependency version mismatch: ' + name)
        rows.append(name)
    if len(rows) != len(set(n.lower() for n in rows)) or not rows:
        raise ValueError('Duplicate or empty Phase 1 requirements')
    from SYSTEM.front_build import research_files
    files = research_files(root)
    aggregate = sha(encode({n: sha(b) for n, b in files.items()}))
    if aggregate != RESEARCH_SHA256:
        raise ValueError('Phase 1 research asset inventory changed')
    return {'status': 'PASS', 'scope': 'Phase 1 research and pinned Python dependencies',
            'requirements_checked': len(rows), 'research_files_checked': len(files),
            'requirements_sha256': LOCK_SHA256, 'research_sha256': aggregate}
