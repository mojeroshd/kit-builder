"""Materialize immutable Phase 1 fixtures without storing duplicate binary aliases.

Only disposable copies gain historical path aliases. Sealed source documents,
receipts and exporters are never rewritten to accommodate repository layout.
"""
import atexit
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


