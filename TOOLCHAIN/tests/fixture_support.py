"""Materialize immutable Phase 1 fixtures without storing duplicate binary aliases.

Only disposable copies gain historical path aliases. Sealed source documents,
receipts and exporters are never rewritten to accommodate repository layout.
"""
import atexit
import contextlib
import hashlib
import sys
from unittest.mock import patch
from functools import cache
import json
from pathlib import Path
import shutil
import tempfile

FIXTURES = Path(__file__).resolve().parents[2] / 'tests' / 'fixtures'


def copy_project(name, destination):
    config = json.loads((FIXTURES / 'projects.json').read_text())[name]
    source = FIXTURES / config['directory']
    destination = Path(destination)
    shutil.copytree(source, destination)
    for alias, canonical in config['copies'].items():
        target = destination / alias
        if target.exists():
            raise ValueError('Fixture alias must not have a second stored copy: ' + alias)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(destination / canonical, target)
    return destination


@cache
def project_fixture(name):
    temporary = tempfile.TemporaryDirectory(prefix='kit-fixture-')
    atexit.register(temporary.cleanup)
    return copy_project(name, Path(temporary.name) / name)


@contextlib.contextmanager
def frozen_ep2_research(project):
    """Offline reproduction only: the single immutable historical EP2 input.

    Current production research binding is never altered; this scoped test
    helper may not be used for any other packet or as an owner authorization.
    """
    project = Path(project)
    ref = json.loads((project / 'PROJECT.json').read_text())['front_research']
    expected = 'e8e38ced661516b58c799170e47840e5a449e578a98bf6c8daafa06d4f8ee184'
    archive = project / ref['file']
    if ref['sha256'] != expected or hashlib.sha256(archive.read_bytes()).hexdigest() != expected:
        raise ValueError('Frozen EP2 research fixture differs; historical replay refused')
    source = FIXTURES / 'frozen-code' / 'ep2-research-bridge.py.txt'
    raw = source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != '61407aad52b19c91b2c4865ffb03c727d4b40ca0135cd06f52d48d6b5e56936e':
        raise ValueError('Frozen EP2 research verifier differs; historical replay refused')
    import types
    module = types.ModuleType('research_bridge')
    module.__file__ = str(source)
    exec(compile(raw, str(source), 'exec'), module.__dict__)
    with patch.dict(sys.modules, {'research_bridge': module}):
        yield
