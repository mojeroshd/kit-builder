"""Build the pinned research tool without building the retired Studio roles.

The full multi-role build remains in SYSTEM.manager for Studio users. This
front-half path reads the same registered sources, preserves their bytes, and
checks their release digests; it does not infer, skip, or rewrite source files.
"""
from pathlib import Path
import hashlib
from SYSTEM.manager import load, safe

RESEARCH_TARGET = 'AI1_Research_Agent/TOOLS/youtube-outlier-research-v1.10.1/'

def research_files(root):
    root = Path(root).resolve()
    registry = load(root)
    result = {}
    for row in registry['files']:
        targets = [t for t in row['targets'] if t.startswith(RESEARCH_TARGET)]
        if not targets:
            continue
        if 'section' in row:
            raise ValueError('Research source needs section expansion; update front build explicitly')
        source = row['source']
        if source.split('/')[0] not in ('SYSTEM', 'RULES', 'tests', '..'):  # .. = archived RULES in repo docs/ (2026-12-11)
            raise ValueError('Invalid research source root')
        raw = safe(root, source).read_bytes()
        if b'{{shared:' in raw:
            raise ValueError('Research source needs shared-fragment expansion; update front build explicitly')
        if hashlib.sha256(raw).hexdigest() != row['release_sha256']:
            raise ValueError('Research source differs from pinned release: ' + source)
        for target in targets:
            name = target[len(RESEARCH_TARGET):]
            safe(root, target)
            if not name or name in result:
                raise ValueError('Invalid or duplicate research target')
            result[name] = raw
    if not result:
        raise ValueError('Pinned research tool assets missing')
    return result


def build_research(root):
    """Materialize only the hash-pinned AI1 research tool; no AI2 build."""
    import sys
    root = Path(root).resolve()
    sys.path.insert(0, str(root / 'SYSTEM/scripts/python'))
    from front_common import publish_dir
    files = research_files(root)
    destination = safe(root, '.front-work/' + RESEARCH_TARGET.rstrip('/'))
    publish_dir(destination, files)
    return destination
