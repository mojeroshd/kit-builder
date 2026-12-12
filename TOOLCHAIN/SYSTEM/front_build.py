"""Materialize the research tool from its source trees.

Simplify round 3 (2026-12-12): the modules.json registry
is deleted; the tool's files are read directly from the
three source roots that hold them (assets, config,
scripts) plus its test tree, preserving bytes. The
aggregate inventory hash in front_recipe still pins the
exact set.
"""
from pathlib import Path

RESEARCH_TARGET = 'AI1_Research_Agent/TOOLS/youtube-outlier-research-v1.10.1/'
TOOL = 'youtube-outlier-research-v1.10.1'
SOURCE_ROOTS = (
    'SYSTEM/assets/research/TOOLS/' + TOOL,
    'SYSTEM/config/research/TOOLS/' + TOOL,
    'SYSTEM/scripts/python/research/TOOLS/' + TOOL,
    'tests/role_tests/scripts/python/research/TOOLS/'
    + TOOL + '/tests',
)


def _safe(root, name):
    p = Path(name)
    if p.is_absolute() or '..' in p.parts or '\\' in name:
        raise ValueError('Unsafe path: ' + name)
    out = root / p
    if not out.resolve().is_relative_to(root.resolve()):
        raise ValueError('Path escapes root')
    if any(x.is_symlink() for x in [out, *out.parents]
           if x.is_relative_to(root)):
        raise ValueError('Symlink prohibited')
    return out


def research_files(root):
    root = Path(root).resolve()
    result = {}
    for rel in SOURCE_ROOTS:
        base = _safe(root, rel)
        if not base.is_dir():
            raise ValueError(
                'Research source tree missing: ' + rel)
        for path in sorted(base.rglob('*')):
            if not path.is_file() or path.is_symlink():
                continue
            if '__pycache__' in path.parts:
                continue
            name = path.relative_to(base).as_posix()
            if rel.endswith('/tests'):
                name = 'tests/' + name
            if name in result:
                raise ValueError(
                    'Duplicate research target: ' + name)
            raw = path.read_bytes()
            if b'{{shared:' in raw:
                raise ValueError(
                    'Research source needs shared-fragment '
                    'expansion; update front build '
                    'explicitly')
            result[name] = raw
    if not result:
        raise ValueError('Pinned research tool assets missing')
    return result


def build_research(root):
    """Materialize only the research tool; no AI2 build."""
    import sys
    root = Path(root).resolve()
    sys.path.insert(0, str(root / 'SYSTEM/scripts/python'))
    from front_common import publish_dir
    files = research_files(root)
    destination = _safe(
        root, '.front-work/' + RESEARCH_TARGET.rstrip('/'))
    publish_dir(destination, files)
    return destination
